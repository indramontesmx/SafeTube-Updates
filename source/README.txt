SafeTube desktop prototype 0.1.2
Windows 10/11: install Python 3.10 or newer from python.org (include Python launcher and Tcl/Tk). Extract the entire ZIP, then double-click Start-SafeTube.bat. Internet needed for initial Pillow installation and video metadata. To build a Windows executable, run Build-EXE.bat; keep the entire dist/SafeTube folder together. Create a shortcut to SafeTube.exe if desired.
Library is stored in %LOCALAPPDATA%\SafeTube, independently of program files. JSON export includes library and settings, not cached thumbnail images. Keep a backup of the full data folder.
This is an early prototype, not a commercial release. No video downloads. Playback uses selected external browser; ads are controlled by that browser/site. Metadata uses oEmbed and thumbnail URL; description and duration are manual. Failed metadata imports can be edited. No music, mobile sync, automatic duration, complete playlist editing, custom quote timing or polished star graphics yet. Windows execution has not been tested. The JSON schema uses UUIDs and UTC timestamps as a starting point for future sync, not a finished sync protocol.

0.1.1: custom half-star graphics, crimson gold and crimson silver, journal rating rendering. Existing library path unchanged. Back up before updating.

0.1.2: mouse wheel routing, virtualised video grid, bounded thumbnail and star caches. Existing data unchanged.

0.1.3: Canvas-based grid, background thumbnail decoding, overscan and cached images. Windows performance not yet tested.

0.1.4: Menu music in Settings and header. Add local audio files; paths are saved, not copied. Enable startup playback if desired. Music pauses on Watch Now and attempts to resume when SafeTube regains focus. Playback and Windows focus behaviour require Windows testing. Audio files are not included in JSON backups.

Version 0.1.5: Run Start-SafeTube.bat first. Requires Python 3.12 (preferred), 3.13 or 3.11 and internet for first dependency installation. Uses a private virtual environment and pygame-ce. Rebuild old executables using Build-EXE.bat. Existing library location unchanged.

0.1.7: Windows native MCI audio replaces pygame. MP3/WAV only; codec availability depends on Windows. Existing track paths preserved. Windows playback not tested.

Display: Settings > Display mode. F11 toggles fullscreen; Escape returns to windowed mode. Welcome is fullscreen and centred.

0.1.8: Permanent bottom-right Close SafeTube button. Settings > Always launch SafeTube in fullscreen > Save settings overrides the last display mode on startup only. Existing data and music engine retained.

0.1.9: Add and edit quotes with separate quote and author prompts. Automatic quotation marks and em dash. Existing quotes preserved; legacy entries split on the last spaced em dash when edited.

0.1.10: Global quote timer, independent quote duration and fade settings, scrollable settings.

0.1.11: Hide individual journal ratings on browsing cards; retain overall ratings, quick notes, dates and full journal ratings on video pages.

0.1.12: Hide journal dates on browsing cards. Dates remain in full video journals.

0.1.13: Polished browsing cards, larger rounded thumbnails, subtle borders, measured title and note layout.

0.1.14: Successful imports show a five-second bottom-left notification. Invalid or duplicate links and missing title metadata retain acknowledgement dialogs.

0.1.15: Centred dark rounded search bar, integrated search icon, placeholder and focus styling. Local library search unchanged.

0.1.16: Ten-second motto interlude between quotes, using existing fade duration and continuous navigation-independent timer. Fixed three-line banner height.

0.1.17: Motto appears first for ten seconds after startup or initial welcome dismissal. Empty quote libraries show the motto.

0.1.18: Redesigned video detail and metadata pages.

0.1.19: Pixel-based eased mouse-wheel scrolling on video detail pages; grid scrolling unchanged.

0.1.20: Ctrl+W closes SafeTube through the normal save and music shutdown routine. Applies to application windows, including fullscreen and welcome; native Windows dialogs may intercept shortcuts.
0.2.0: Creators library, local profile pictures, creator links on cards and creator-specific collections. Existing videos match by channel URL where available or unique channel name. Metadata retrieval depends on YouTube public pages; manual name fallback available.

0.2.3: Video cards display creator names and avatars only for creators in your Creators library. Original channel metadata is retained.

0.2.3: Dark rounded scrollbars with blue hover and drag states.

0.2.5: Registered creator links on video cards highlight blue and show a hand cursor on hover over the name or avatar.

0.2.5: Eight-second native startup animation, original WAV chime, click/Enter/Space/Escape to skip. Settings controls intro and sound independently.

0.2.6: Startup fallback, delayed intro launch, reduced animation rendering load. Safe-Start.bat bypasses the intro. Startup errors are logged in %LOCALAPPDATA%\SafeTube\startup-error.log.

0.2.8: Cached startup logo and glow opacity frames, 60 FPS target with monotonic deadlines and redundant canvas updates avoided.

0.2.9: Bundled pre-rendered intro frames; main window hidden until intro and welcome finish.

0.2.10: Removed startup sound effects, audio asset and sound setting. Intro visuals and menu music unchanged.

0.2.11: Borderless window now uses native fullscreen rather than the taskbar-excluding desktop work area. Windows manages taskbar visibility and focus. Esc returns to windowed mode.

0.2.12: Menu music uses pygame-ce/SDL_mixer with a 4096-sample buffer instead of Windows MCI. Launch/build scripts install the new dependency. Fullscreen and intro unchanged.

0.2.13: Explicit pygame imports and PyInstaller collection, dependency checks include mixer, music dialog raised above fullscreen. Use Start-SafeTube.bat or rebuild the EXE; do not launch an older EXE.

0.2.14: Restored dependency-free Windows audio; require two stopped status checks before advancing tracks. Retained music dialog foreground fix.

0.2.15: Music status queries deferred until expected track end; pause time accounted for. Music settings stays above fullscreen and uses an application-modal grab until closed. No new dependencies.

0.2.16: Midnight Graphite skin, static gradient card surfaces, subtle grain, blue navigation selection and hover styling. Music unchanged.

0.2.17: Skins tab with six selectable palettes, immediate application and persistent selection. Native dialogs and intro retain their own appearance. Audio unchanged.

0.2.18: Video detail pages hide unregistered creator names; duration and stored channel metadata are preserved.

0.2.19: Added Bliss cream and sage skin with alternate leaf branding and light-theme text contrast. Startup animation and music unchanged.

0.2.20: Bliss-specific silent startup with bundled 30 FPS swaying leaf frames, cream motto and expanded matching welcome branding. Other skins retain original intro.

0.2.21: Simplified Home footer: Reshuffle only for a single page; Previous/Next only when navigation is possible. Removed page counter, end-of-pool label and duplicate cycle button.

0.2.22: Startup intro and welcome no longer force topmost or grab input. Destroy startup windows before revealing the main window; clear topmost when applying display mode. Windows Alt-Tab requires verification.

0.2.23: Centred creator profile header, larger 136px avatar, centred name and video count, management buttons in top toolbar.

0.2.24: Creator list opens profiles by clicking avatar or name, with skin-aware hover colour and hand cursor. Removed View creator button.

0.2.25: Wider sidebar, bold left-aligned navigation and antialiased skin-aware icons.

0.2.26: Five skin-aware action icons with hover tooltips: Add New Video, Music/Sound, Settings, Reshuffle Videos and Close SafeTube. Existing actions retained.

0.2.27: Azure Dream skin with original looping blue ribbon background in video grids. Settings > Animate Azure Dream background toggles motion. Other screens use matching solid palette; original startup retained.

0.2.28: Highest-resolution thumbnail retrieval with validated fallback images. Settings > Upgrade existing thumbnails checks the saved library in the background, preserving existing images unless a larger one is available. Reopen a page to see updated images.

0.2.29: Azure Dream animated background extended to video detail page margins; central content remains opaque for readability. Existing animation toggle respected.

0.2.30: Azure Dream native 1080p ribbon frames; adjustable 0–100% opacity for video grid cards and detail content surface. Native controls and sidebar remain solid. Save settings to apply.

0.2.31: Home shuffle icon and conditional pagination share the bottom exit row; shuffle tooltip renamed Shuffle Videos.

0.2.32: Home now scrolls the full shuffled library without pagination. Footer card-size slider adjusts columns and fits whole rows where space permits.

0.2.33: All videos has a skin-aware Sort by menu, default Title A–Z, with persistent selection. Unrated/unopened/unnamed items sort last in their respective categories. Home shuffle unchanged.

0.2.34: Wall and Gallery views; keyboard, wheel and click navigation. Gallery uses a lightweight simulated 3D canvas layout.

0.2.35: Optional Creator Spotlight, 15-minute default interval, 12-second in-app bubble, click avatar/name to revisit saved creator. Settings enable/disable and interval.

0.2.36: Added 1, 2 and 3 minute Creator Spotlight intervals. Existing defaults unchanged.

0.2.37: Spotlight hover hold, bounce/slide transitions, creator video counts and average ratings across Spotlight, directory and profile. Unrated videos excluded.

0.2.38: Christmas Classic skin, festive tree logo, red Watch Now button, gold accents, seasonal welcome and eight-second silent snowfall intro (pre-rendered frames). Select in Skins; intro plays on next startup if enabled.

0.2.39: List view, duration metadata and badges, animated Watch Now hover. Existing durations are fetched in background when available; reopen a view to see newly fetched values.

0.2.40: List redraw feedback loop fixed; first launch resets view to Wall. Safe-Start also selects Wall.

0.2.41: Improved duration extraction, retry pass and Settings refresh for missing durations. Existing valid durations retained.

0.2.42: Additional duration metadata sources and validated manual duration editing.

0.2.43: Independent Home and All videos view preferences, migrated from previous shared preference. Optional yt-dlp metadata-only fallback for missing durations; launcher installs dependency automatically. EXE build bundles extractor. No media downloads.

0.2.44: Subtle feathered glass highlight on large video detail thumbnails across all skins; original cached images unchanged.

0.2.45: Glass-coated thumbnails with silver edge, diagonal reflection and soft glints across wall, gallery, list and detail views.

0.2.46: Stronger glass-window reflection and persistent Settings toggle for thumbnail glass finish across all views.

0.2.47: Creator Spotlight persists across page navigation and settings saves while enabled. Existing timeout, hover hold, animation and explicit dismissal remain unchanged.

0.2.48: Gallery cards copy the shared skin surface before drawing, preventing thumbnail contamination. Cache keys include thumbnail identity and modification time. Pending resize redraws are cancelled on navigation.

0.2.49: Gallery title limited to two measured lines; dedicated creator avatar/name row and rating spacing.

0.2.50: Gallery wheel input coalescing, cached final perspective PhotoImages, reused fonts and idle neighbour prewarming.

0.3.0 Discovery Update
Search dropdown: SafeTube Search, YouTube Search, YouTube Creator Search.
For external search, enable YouTube Data API v3 in Google Cloud Console, create an API key restricted to that API, then paste it in SafeTube Settings and save. The key is stored locally in a separate plaintext file, not in library exports. Do not share it. Each explicit search returns up to 25 results. No video downloads. Manual imports remain available.

0.3.1: Canvas-based Discovery results, Wall/Gallery/List, explicit paginated Load more results.

0.3.2: Independent in-session search drafts and cached discovery results, including pagination and background completion. Select the search mode again to restore results.

0.3.3: Skin-matched journal editor, notebook-and-pen button, click/drag half-star ratings; S+ retained.

0.3.4: Search controls exclusive to Home and its Discovery results; local search results displayed on Home, All videos always unfiltered.

0.3.5: Home card size labels removed. Home exposure tracking counts visible videos once per shuffle or launch, persists counts and cooldowns, and excludes cooling videos on subsequent Home renders. Settings: 1–9999 appearances and days. Searches and other tabs unaffected.

0.3.6: Drag beyond five stars to select S+ with crimson/gold stars and a short sparkle/pop animation. Arrow keys also support S+.

0.3.7: Restored established S+ palette in journal selector; retained achievement animation. Icon-only journal action beside Watch Now in all skins.

0.3.8: Add Rating icon tooltip and dialog labels; saving a rating starts or restarts the configured Home cooldown.

0.3.9: Video detail page draws static content directly on the canvas to reduce native-widget scrolling artefacts; interactive buttons retained. Azure Dream retains its existing renderer.

0.3.10: Quick and detailed rating notes are optional; rating-only entries retain normal rating and Home cooldown behaviour.

0.3.11: List view displays the full cached five-star rating graphic, including half stars and original S+ colours.

0.3.12: Separate creator link and duration on video detail pages; duration stays neutral and non-clickable.

0.3.13: Low overall ratings (0.5–2.5) excluded from normal Home rotation; configurable Redemption popup, persistent interval and rotating candidates.

0.3.14: Blacklist tab with independent sorting and Wall/Gallery/List preferences. Overall ratings 0.5–2.5 are excluded from ordinary library views and search; first low rating requires confirmation. Redemption reminders remain optional.

0.3.15: Blacklist warning now has the same opt-out wording as Welcome; Settings > Show blacklist warning restores it. Unchecked warnings repeat; cancelling does not change the preference.

0.3.16: Video creator labels are restricted to saved creators, including Discovery video results and Redemption reminders. Creator search and metadata editing retain names.

0.3.17: Compact skin-coloured monochrome trapdoor illustration in the Blacklist warning.

0.3.18: Borderless rounded rating and blacklist dialogs; approved monochrome illustration restored at larger size.

0.3.19: Crimson Blacklist confirmation button with bold white text and hover feedback.

0.3.20: Full API descriptions for new imports; lazy recovery of missing or visibly truncated descriptions on video pages. Manual edits protected.

0.3.21: Rounded 50% alpha description panel with three-line preview and Show more / Show less on video pages.

0.3.22: Clickable HTTP/HTTPS and www description links, using the configured browser.

0.3.23: Creator Spotlight excludes unrated creators using the existing overall creator rating.

0.3.24: Search selector toggles closed on a second click; selecting the current mode dismisses without resetting search. Escape and outside clicks dismiss the popup.

0.4.0: New default Home dashboard, monthly rating leaderboard and random creator dock. Former Home renamed Discover; existing rotation settings retained.

0.4.1: Rose-red hollow/filled Favourite heart beside Watch Now.

0.4.2: Search entry explicit click focus, stable placement and full input-area activation.

0.4.3: Sidebar font selector in Settings, with installed font families, preview and reset.

0.4.4: Persistent header date and live 24-hour clock, using local system time and active skin colours.

0.4.6: Settings now offers 24-hour or 12-hour (AM/PM) header clock format. Changes apply on Save settings and persist.
0.4.7: Creator pages can switch between local library and paginated YouTube uploads using the existing API key and Add controls.

0.4.8: Single creator view toggle and YouTube-only Latest, Popular and Oldest sorting. Popular uses channel search and may be limited by YouTube; Oldest indexes uploads before displaying results.

0.4.9: Click YouTube video cards to preview without importing; Watch Now, description and Add to SafeTube. Saved cards open normal video pages.

0.4.10: YouTube result thumbnail duration badges; preview playback disabled until added, with plus icon and tooltip.

0.4.11: YouTube result cards show thumbnail-only duration, view counts and upload dates; animated loading ring.

0.4.12: Simplified view counts and relative upload ages in YouTube cards.

0.4.13: Video detail pages show compact views and relative upload age, including Azure and previews. Missing saved metadata is fetched when opened with a configured API key.

0.4.14: Creator rating displays S+ instead of 5.5 on profile, list and spotlight; other averages unchanged.

0.4.15: Hover-only clear-search cross inside Discover search field; clears active results and restores input focus.

0.4.16: Discover search mode selector is icon-only with a hover tooltip; dropdown choices retain their labels.

0.4.17: Playlist editor with outline icons, library selection and drag ordering.

0.4.18: Sidebar reorder toggle with persistent drag-and-drop order; outline Food playlist icon.

0.4.19: YouTube result card hover outlines, Add hover highlight and brief confirmation pulse; Added stays highlighted.

0.4.20: Discover defaults to four columns and fits two complete rows where window height permits; preserves thumbnail aspect ratio and adapts note preview length.

0.4.21: Creators list uses native canvas items instead of scrolling embedded widgets to reduce Windows repaint tearing.

0.4.22: Obsidian static perforated-metal canvas backgrounds, graphite panels and champagne-gold rotating quotes. Other skins unchanged.

0.4.23: Fix metallic canvas event tag: use a non-window Tcl binding tag, preserving background rendering and existing page bindings.
0.4.24: Obsidian translucent canvas cards, creator rows, journal, home greeting, creator dock and leaderboard rows.

0.4.25: Fix Home leaderboard startup by assigning the custom scrollbar callback directly.

0.4.26: Creators Spotlight View, responsive centred grid and saved view preference.

0.4.27: Shared circular creator avatars now use the thumbnail glass effect and respect the gloss setting.

0.4.28: Creator pages use four columns in Wall view for both SafeTube and YouTube uploads. Other views retain their existing layouts.

0.4.29: Obsidian startup intro uses the shared metallic texture, composited logo frames and fading gold motto. Other skins unchanged.

0.4.30: Gallery cards now use a full-sheet glass reflection behind thumbnails and text, preserving translucent Obsidian surfaces and respecting the gloss setting.

0.4.31: Obsidian structural panels and search surround use 25% texture blending; existing content surfaces unchanged.

0.4.32: Renamed Add Rating to Review and Personal journal to Reviews, including review dialog labels. Existing data unchanged.

0.4.33: Added List view to Favourites with independent saved layout preference.

0.4.34: Home greeting replaced with large skin-aware SafeTube logo and existing rotating quote; removed central date.

0.4.35: Creator profile and spotlight show YouTube subscriber counts, refreshed asynchronously using the configured API key.

0.4.36: Default intro composites the solid logo over the textured background, retaining the glow and fade.

0.4.37: Creator-specific mini search in library and YouTube views; unified toolbar and local List mode.

0.4.38: Rounded antialiased creator mini search pill, placeholder, integrated clear and search icons, focus and hover styling.

0.4.39: Automatic 25-result pagination in YouTube searches and creator browsing; Gallery loads at the final card. Click error status to retry.
