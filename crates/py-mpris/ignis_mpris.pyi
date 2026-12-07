"""
`ignis_mpris` tracks and controls media players on GNU/Linux desktops that implement the
[MPRIS D-Bus Interface Specification](https://specifications.freedesktop.org/mpris/latest/).

[`MprisService`][] watches the session bus for players. Each player is exposed as a
[`Player`][], whose properties are kept in sync with the player. Changes are observed by
registering callbacks with the `connect_*` methods.

# Example
```python
import asyncio
from ignis_mpris import MprisService, Player


def setup_player(player: Player) -> None:
    print("Player:", player.identity)
    player.connect_metadata(lambda metadata: print("Now playing:", metadata.title))
    player.connect_removed(lambda: print("Player closed"))


async def main() -> None:
    service = MprisService()
    await service.run()

    # Players which were already running
    for player in service.players:
        setup_player(player)

    # Players which appear later
    service.connect_player_added(setup_player)

    await asyncio.Event().wait()


asyncio.run(main())
```
"""

from pathlib import Path
from typing import Any, Final, final

from ignis_core import ConnectionHandle

@final
class LoopStatus:
    """
    The looping behavior of a player.
    """

    None_: Final[LoopStatus]
    """
    The playback will stop when there are no more tracks to play.
    
    Named `None_` because `None` is a reserved keyword in Python.
    """
    Playlist: Final[LoopStatus]
    """
    The playback loops through a list of tracks.
    """
    Track: Final[LoopStatus]
    """
    The current track will start again from the beginning once it has finished playing.
    """
    def __int__(self, /) -> int: ...
    def __repr__(self, /) -> str: ...

@final
class Metadata:
    """
    Metadata of the current track.

    Fields are parsed from the
    [MPRIS metadata](https://specifications.freedesktop.org/mpris/latest/Track_List_Interface.html#Mapping:Metadata_Map)
    reported by the player. A field is `None` if the player doesn't provide it.
    """
    @property
    def album(self, /) -> str | None:
        """
        The album name.
        """
    @property
    def album_artist(self, /) -> str | None:
        """
        The album artist(s).
        """
    @property
    def art_url(self, /) -> str | None:
        """
        The location of an image representing the track or album, as a URI.

        See also [`Player.cached_cover_art`][], which provides a local copy of the image.
        """
    @property
    def artist(self, /) -> str | None:
        """
        The track artist(s).
        """
    @property
    def as_text(self, /) -> str | None:
        """
        The track lyrics.
        """
    @property
    def audio_bpm(self, /) -> str | None:
        """
        The speed of the music, in beats per minute.
        """
    @property
    def auto_rating(self, /) -> str | None:
        """
        An automatically-generated rating, based on things such as how often it has been played.

        It is in the range from 0.0 to 1.0.
        """
    @property
    def comment(self, /) -> str | None:
        """
        A (list of) freeform comment(s).
        """
    @property
    def composer(self, /) -> str | None:
        """
        The composer(s) of the track.
        """
    @property
    def content_created(self, /) -> str | None:
        """
        When the track was created, as an ISO 8601 date.
        """
    @property
    def disc_number(self, /) -> str | None:
        """
        The disc number on the album that this track is from.
        """
    @property
    def first_used(self, /) -> str | None:
        """
        When the track was first played, as an ISO 8601 date.
        """
    @property
    def genre(self, /) -> str | None:
        """
        The genre(s) of the track.
        """
    @property
    def last_used(self, /) -> str | None:
        """
        When the track was last played, as an ISO 8601 date.
        """
    @property
    def length(self, /) -> int | None:
        """
        The duration of the track in microseconds.
        """
    @property
    def lyricist(self, /) -> str | None:
        """
        The lyricist(s) of the track.
        """
    @property
    def title(self, /) -> str | None:
        """
        The track title.
        """
    @property
    def track_id(self, /) -> str | None:
        """
        The unique identifier of the track within the context of the player's track list.

        Pass it to [`Player.set_position`][].
        """
    @property
    def track_number(self, /) -> int | None:
        """
        The track number on the album disc.
        """
    @property
    def url(self, /) -> str | None:
        """
        The location of the media file, as a URI.
        """
    @property
    def use_count(self, /) -> int | None:
        """
        The number of times the track has been played.
        """
    @property
    def user_rating(self, /) -> float | None:
        """
        A user-specified rating, in the range from 0.0 to 1.0.
        """

@final
class MprisService:
    """
    A service which tracks media players on the session bus.

    A player is any D-Bus client which owns a name starting with `org.mpris.MediaPlayer2`.

    Cover arts are cached in `$XDG_CACHE_HOME/ignis-mpris/images`.
    """
    def __new__(cls, /) -> MprisService: ...
    def connect_player_added(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new [`Player`][] when a player appears on
        the bus.

        It is not called for players that are already running when the service starts. Use
        [`players`][] to get them.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_player_added`][].
        """
    def connect_player_removed(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the [`Player`][] when a player disappears from
        the bus, e.g. when it is closed.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_player_removed`][].
        """
    def disconnect_player_added(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_player_added`][].
        """
    def disconnect_player_removed(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_player_removed`][].
        """
    @property
    def players(self, /) -> list[Player]:
        """
        The currently running players.
        """
    def run(self, /) -> Any:
        """
        Runs the service.

        Connects to the session bus, adds players which are already running and starts watching for
        players appearing and disappearing in the background. Must be called only once.

        Players that fail to initialize are skipped.

        Raises `OSError` if connecting to the session bus fails.
        """

@final
class PlaybackStatus:
    """
    The playback state of a player.
    """

    Paused: Final[PlaybackStatus]
    """
    A track is currently paused.
    """
    Playing: Final[PlaybackStatus]
    """
    A track is currently playing.
    """
    Stopped: Final[PlaybackStatus]
    """
    There is no track currently playing.
    """
    def __int__(self, /) -> int: ...
    def __repr__(self, /) -> str: ...

@final
class Player:
    """
    A media player.

    Its properties are kept in sync with the player. A property the player doesn't provide has
    a default value (e.g. `False` or an empty string).

    Each property, e.g. `volume`, has a `connect_volume` method which registers a callback
    called with the new value when it changes, and a `disconnect_volume` method which
    unregisters it:

    ```python
    print(player.volume)
    handle = player.connect_volume(lambda volume: print("New volume:", volume))
    player.disconnect_volume(handle)
    ```

    Methods which call the player (e.g. [`play`][]) return awaitables and raise `OSError` if
    the D-Bus call fails.
    """
    @property
    def cached_cover_art(self, /) -> Path | None:
        """
        The path to a local copy of the current track's cover art ([`Metadata.art_url`][] of
        [`metadata`][]).

        The image is downloaded (`http` and `https` URIs) or copied (`file` URIs) into the cache
        directory. `None` if the cover art can't be cached.
        """
    @property
    def can_control(self, /) -> bool:
        """
        Whether the player can be controlled.

        If not, calling any method will likely fail.
        """
    @property
    def can_go_next(self, /) -> bool:
        """
        Whether [`next`][] is expected to skip to the next track.
        """
    @property
    def can_go_previous(self, /) -> bool:
        """
        Whether [`previous`][] is expected to skip to the previous track.
        """
    @property
    def can_pause(self, /) -> bool:
        """
        Whether playback can be paused using [`pause`][] or [`play_pause`][].
        """
    @property
    def can_play(self, /) -> bool:
        """
        Whether playback can be started using [`play`][] or [`play_pause`][].
        """
    @property
    def can_quit(self, /) -> bool:
        """
        Whether the player can be closed with [`quit`][].
        """
    @property
    def can_raise(self, /) -> bool:
        """
        Whether the player can be brought to the front with [`raise_`][].
        """
    @property
    def can_seek(self, /) -> bool:
        """
        Whether the position can be changed using [`seek`][] and [`set_position`][].
        """
    @property
    def can_set_fullscreen(self, /) -> bool:
        """
        Whether the player's fullscreen state can be changed.
        """
    def connect_cached_cover_art(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`cached_cover_art`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_cached_cover_art`][].
        """
    def connect_can_control(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_control`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_control`][].
        """
    def connect_can_go_next(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_go_next`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_go_next`][].
        """
    def connect_can_go_previous(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_go_previous`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_go_previous`][].
        """
    def connect_can_pause(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_pause`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_pause`][].
        """
    def connect_can_play(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_play`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_play`][].
        """
    def connect_can_quit(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_quit`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_quit`][].
        """
    def connect_can_raise(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_raise`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_raise`][].
        """
    def connect_can_seek(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_seek`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_seek`][].
        """
    def connect_can_set_fullscreen(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`can_set_fullscreen`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_can_set_fullscreen`][].
        """
    def connect_desktop_entry(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`desktop_entry`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_desktop_entry`][].
        """
    def connect_fullscreen(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`fullscreen`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_fullscreen`][].
        """
    def connect_has_track_list(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`has_track_list`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_has_track_list`][].
        """
    def connect_identity(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`identity`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_identity`][].
        """
    def connect_loop_status(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`loop_status`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_loop_status`][].
        """
    def connect_maximum_rate(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`maximum_rate`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_maximum_rate`][].
        """
    def connect_metadata(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`metadata`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_metadata`][].
        """
    def connect_minimum_rate(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`minimum_rate`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_minimum_rate`][].
        """
    def connect_playback_status(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`playback_status`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_playback_status`][].
        """
    def connect_position(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`position`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_position`][].
        """
    def connect_rate(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`rate`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_rate`][].
        """
    def connect_removed(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called without arguments when the player disappears from
        the bus, e.g. when it is closed.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_removed`][].
        """
    def connect_shuffle(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`shuffle`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_shuffle`][].
        """
    def connect_supported_mime_types(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`supported_mime_types`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_supported_mime_types`][].
        """
    def connect_supported_uri_schemes(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`supported_uri_schemes`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_supported_uri_schemes`][].
        """
    def connect_volume(self, /, callback: Any) -> ConnectionHandle:
        """
        Registers a callback which is called with the new value when [`volume`][] changes.

        Returns a [`ConnectionHandle`][] to pass to [`disconnect_volume`][].
        """
    @property
    def desktop_entry(self, /) -> str:
        """
        The basename of the player's desktop entry, e.g. `"vlc"` for `vlc.desktop`.

        Empty if the player doesn't provide it.
        """
    def disconnect_cached_cover_art(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_cached_cover_art`][].
        """
    def disconnect_can_control(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_control`][].
        """
    def disconnect_can_go_next(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_go_next`][].
        """
    def disconnect_can_go_previous(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_go_previous`][].
        """
    def disconnect_can_pause(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_pause`][].
        """
    def disconnect_can_play(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_play`][].
        """
    def disconnect_can_quit(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_quit`][].
        """
    def disconnect_can_raise(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_raise`][].
        """
    def disconnect_can_seek(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_seek`][].
        """
    def disconnect_can_set_fullscreen(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_can_set_fullscreen`][].
        """
    def disconnect_desktop_entry(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_desktop_entry`][].
        """
    def disconnect_fullscreen(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_fullscreen`][].
        """
    def disconnect_has_track_list(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_has_track_list`][].
        """
    def disconnect_identity(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_identity`][].
        """
    def disconnect_loop_status(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_loop_status`][].
        """
    def disconnect_maximum_rate(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_maximum_rate`][].
        """
    def disconnect_metadata(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_metadata`][].
        """
    def disconnect_minimum_rate(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_minimum_rate`][].
        """
    def disconnect_playback_status(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_playback_status`][].
        """
    def disconnect_position(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_position`][].
        """
    def disconnect_rate(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_rate`][].
        """
    def disconnect_removed(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_removed`][].
        """
    def disconnect_shuffle(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_shuffle`][].
        """
    def disconnect_supported_mime_types(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_supported_mime_types`][].
        """
    def disconnect_supported_uri_schemes(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_supported_uri_schemes`][].
        """
    def disconnect_volume(self, /, handle: ConnectionHandle) -> None:
        """
        Unregisters a callback registered with [`connect_volume`][].
        """
    @property
    def fullscreen(self, /) -> bool:
        """
        Whether the player is occupying the fullscreen.
        """
    @property
    def has_track_list(self, /) -> bool:
        """
        Whether the player has a track list.
        """
    @property
    def identity(self, /) -> str:
        """
        A friendly name to identify the player to users, e.g. `"VLC media player"`.
        """
    @property
    def loop_status(self, /) -> LoopStatus:
        """
        The current loop status. Change it with [`set_loop_status`][].
        """
    @property
    def maximum_rate(self, /) -> float:
        """
        The maximum value which [`rate`][] can take.
        """
    @property
    def metadata(self, /) -> Metadata:
        """
        The metadata of the current track.
        """
    @property
    def minimum_rate(self, /) -> float:
        """
        The minimum value which [`rate`][] can take.
        """
    def next(self, /) -> Any:
        """
        Skips to the next track in the tracklist.

        If there is no next track (and endless playback and track repeat are both off), stops
        playback. See [`can_go_next`][].
        """
    def open_uri(self, /, uri: str) -> Any:
        """
        Opens the URI and starts playing it.

        The URI scheme should be one of [`supported_uri_schemes`][] and the media type should be one
        of [`supported_mime_types`][].
        """
    def pause(self, /) -> Any:
        """
        Pauses playback.

        If playback is already paused, this has no effect. See [`can_pause`][].
        """
    def play(self, /) -> Any:
        """
        Starts or resumes playback.

        If already playing, this has no effect. See [`can_play`][].
        """
    def play_pause(self, /) -> Any:
        """
        Pauses playback if it's playing, otherwise starts or resumes it.
        """
    @property
    def playback_status(self, /) -> PlaybackStatus:
        """
        The current playback status.
        """
    @property
    def position(self, /) -> int:
        """
        The current track position in microseconds.

        The position is computed locally from the last position reported by the player, the
        playback status and the rate. Callbacks registered with [`connect_position`][] are
        called every 200 milliseconds.
        """
    def previous(self, /) -> Any:
        """
        Skips to the previous track in the tracklist.

        If there is no previous track (and endless playback and track repeat are both off), stops
        playback. See [`can_go_previous`][].
        """
    def quit(self, /) -> Any:
        """
        Asks the player to quit.

        The player may ignore this. See [`can_quit`][].
        """
    def raise_(self, /) -> Any:
        """
        Asks the player to bring its user interface to the front.

        The player may ignore this. See [`can_raise`][].

        Named `raise_` because `raise` is a reserved keyword in Python.
        """
    @property
    def rate(self, /) -> float:
        """
        The current playback rate, where `1.0` is the normal speed. Change it with
        [`set_rate`][].
        """
    def seek(self, /, offset: int) -> Any:
        """
        Seeks forward in the current track by `offset` microseconds.

        A negative value seeks back. Seeking past the end of the track skips to the next track.
        See [`can_seek`][].
        """
    def set_loop_status(self, /, value: LoopStatus) -> Any:
        """
        Sets the loop status.

        Updates [`loop_status`][] if the call succeeds.
        """
    def set_position(self, /, track_id: str, position: int) -> Any:
        """
        Sets the position of the current track to `position` microseconds.

        `track_id` must be [`Metadata.track_id`][] of the current track, otherwise the call is
        ignored. This prevents seeking in the wrong track if it has changed in the meantime.
        See [`can_seek`][].

        Raises `ValueError` if `track_id` is not a valid D-Bus object path.
        """
    def set_rate(self, /, value: float) -> Any:
        """
        Sets the playback rate.

        The value must be in the range from [`minimum_rate`][] to [`maximum_rate`][]. Updates
        [`rate`][] if the call succeeds.
        """
    def set_shuffle(self, /, value: bool) -> Any:
        """
        Enables or disables shuffle.

        Updates [`shuffle`][] if the call succeeds.
        """
    def set_volume(self, /, value: float) -> Any:
        """
        Sets the volume level.

        Negative values are treated as `0.0`. Updates [`volume`][] if the call succeeds.
        """
    @property
    def shuffle(self, /) -> bool:
        """
        Whether tracks are played in a random order. Change it with [`set_shuffle`][].
        """
    def stop(self, /) -> Any:
        """
        Stops playback.
        """
    @property
    def supported_mime_types(self, /) -> list[str]:
        """
        The MIME types supported by the player, e.g. `"audio/mpeg"`.
        """
    @property
    def supported_uri_schemes(self, /) -> list[str]:
        """
        The URI schemes supported by the player, e.g. `"file"` or `"http"`.

        A URI passed to [`open_uri`][] should use one of them.
        """
    @property
    def volume(self, /) -> float:
        """
        The volume level, where `0.0` is muted and `1.0` is a sensible maximum. Change it with
        [`set_volume`][].
        """
