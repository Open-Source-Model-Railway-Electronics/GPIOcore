#include "soundplayer.h"

#include <QAudioOutput>
#include <QCoreApplication>
#include <QDir>
#include <QFileInfo>
#include <QMediaPlayer>
#include <QSettings>
#include <QStandardPaths>
#include <QUrl>

namespace {

const QString kFolderKey = QStringLiteral("sound/folder");
const QString kMutedKey  = QStringLiteral("sound/muted");

// Qt Multimedia: on Windows the Windows Media Foundation plugin plays MP3
class MediaBackend : public SoundPlayer::Backend
{
public:
    MediaBackend() { m_player.setAudioOutput(&m_output); }
    void play(const QString &file) override
    {
        m_player.stop();                          // the same track again starts from the beginning
        m_player.setSource(QUrl::fromLocalFile(file));
        m_player.play();
    }
    void stop() override { m_player.stop(); }

private:
    QAudioOutput m_output;
    QMediaPlayer m_player;
};

} // namespace

SoundPlayer::SoundPlayer(QObject *parent)
    : QObject(parent),
      m_folder(QSettings().value(kFolderKey).toString()),
      m_muted(QSettings().value(kMutedKey, false).toBool())
{
    if (m_folder.isEmpty())
        m_folder = defaultFolder();
}

SoundPlayer::~SoundPlayer() = default;

QString SoundPlayer::defaultFolder()
{
    return QDir(QStandardPaths::writableLocation(QStandardPaths::DocumentsLocation))
        .filePath(QStringLiteral("IOcore/sounds"));
}

void SoundPlayer::setBackend(Backend *backend)
{
    m_backend.reset(backend);
}

SoundPlayer::Backend *SoundPlayer::backend()
{
    if (!m_backend)
        m_backend = std::make_unique<MediaBackend>();
    return m_backend.get();
}

void SoundPlayer::setFolder(const QString &dir)
{
    m_folder = dir;
    QSettings().setValue(kFolderKey, dir);
}

void SoundPlayer::setMuted(bool muted)
{
    m_muted = muted;
    QSettings().setValue(kMutedKey, muted);
    if (muted)
        stop();
}

QString SoundPlayer::trackFile(int track) const
{
    if (folder().isEmpty() || track <= 0)
        return QString();
    // only what the DFPlayer finds: 0001.mp3 (the case does not matter on Windows)
    const QString name = QStringLiteral("%1.mp3").arg(track, 4, 10, QLatin1Char('0'));
    const QString file = QDir(folder()).filePath(name);
    if (QFileInfo(file).isFile())
        return file;
    // not in the user's folder: the free sounds that come with the program (sounds/MP3 next to the exe)
    const QString shipped = QDir(QCoreApplication::applicationDirPath()).filePath(QStringLiteral("sounds/MP3/") + name);
    return QFileInfo(shipped).isFile() ? shipped : QString();
}

void SoundPlayer::playTrack(int track)
{
    if (track <= 0)
    {
        stop();
        return;
    }
    if (isMuted())
        return;
    if (folder().isEmpty())
    {
        if (!m_hinted)
            emit message(tr("Sound effect track %1: choose a sound folder (View > Sound folder…) to hear it.").arg(track));
        m_hinted = true;
        return;
    }
    const QString file = trackFile(track);
    if (file.isEmpty())
    {
        emit message(tr("%1 not found in %2").arg(QStringLiteral("%1.mp3").arg(track, 4, 10, QLatin1Char('0')),
                                                  QDir::toNativeSeparators(folder())));
        return;
    }
    backend()->play(file);
}

void SoundPlayer::stop()
{
    if (m_backend)                              // nothing played yet: no need to start Qt Multimedia
        m_backend->stop();
}
