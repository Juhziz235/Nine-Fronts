EA has not endorsed and does not support this product.

# Nine Fronts | The Tigress and the Missing Rivals

Free, noncommercial, unofficial single-player modification for the Windows Steam edition of Command & Conquer Generals Zero Hour. This is a modified work, dated 18 December 2026. It is independent of the publisher and the three community projects credited below.

Choose any of ten generals. Face the other nine, once each. Hold the bridges against Fai, spot Juhziz’s bikes before they reach your supplies, and try the campaign as the Tigress herself.

The full edition gives each player nine Challenge stages, playable Leang in Challenge and Skirmish, and general-specific upgrades. The two standalone missions let you play as Alexander without installing the full edition. This project has no ads, fees, donations or paid features.

## Play

1. Install the game, choose its language in Steam and start it normally once. Close the game and keep Steam open.
2. On GitHub, choose **Code → Download ZIP**. Extract the entire folder somewhere writable **outside** the game, Workshop and saved-game folders. Use a short path with plain English letters and no spaces if the original launcher fails to read your path.
3. Install Python 3.9 or later for Windows with either the Python launcher or Python on PATH. The builder uses the standard library. No network connection, package manager or administrator privileges are needed by the builder.
4. Open **Play.cmd**. It reads the installed archives, builds `output/NineFronts.big` and starts the game with that file for this session. To build without launching, use **Build.cmd**. You can also drop the Steam Zero Hour game directory onto either script to choose that installation.
5. Select **Challenge** or **Skirmish**. To play the stock game again, exit and launch normally from Steam. Do not stack gameplay mods. This build is for single-player use.

Re-run Play.cmd after switching Steam language. To rebuild explicitly after a game update, use Build.cmd. Local build reports live in `qa`. Remove the extracted folder to remove the builder and generated package. This leaves your saves intact. The builder never installs files into the game itself.

## Save compatibility

Mission-start checkpoints and saves made during a battle have different formats. The new challenge titles include **[NF]**. Your game continues to use its usual save folder. Keep backups and give manual saves a distinct name.

* Stock stage 7 checkpoints that used to point at Leang now load Fai through a compatibility map. Leang has her own final-stage path.
* **Import checkpoints.cmd** is optional. With the game closed, run it once if an older stage 7–9 checkpoint points to a different map from the new route. A stock Infantry stage 8 checkpoint, for example, should now lead to Demolition. Where a conversion is needed the importer adds a separate **[NF]** copy. It leaves existing files in place and skips full battle saves.
* A manual save already contains a world. Return to the mod version that created it. Start the mission again to see a changed opening or layout. Select a mission-start entry to replay the opening. To resume after the opening, save after the controls return.

## Standalone missions

The two custom missions are **Fai at the Crossings** and **Juhziz in the Minefield**. Each starts you as Super Weapon General Alexander with a Command Center and one dozer. Choose a difficulty in the game's single-player custom mission menu. Win by eliminating the enemy's production facilities.

To generate the optional maps yourself, run **py -3 missions.py** from this folder with the same Python installation. This writes the two editable map folders to **missions/**. To play locally, copy the two folders under your Zero Hour user Maps directory with the game closed. Keep just one copy of each mission if you also subscribe to it in the Workshop. Only the full local build provides the complete Challenge sequence, automatic checkpoints and army changes.

## Challenge routes

The seven returning generals keep their first six matchups, then fight Infantry, Demolition and Leang. Infantry finishes with Toxin, Demolition and Leang. Demolition ends with Laser, Infantry and Leang. Leang fights the other nine generals, ending with Stealth, Infantry and Demolition. No route includes a mirror match.

## Two new battles

**General Fai • Infantry** — Three fortified approaches cross EA’s Bridge Busters terrain. Watch the central crossing, the flank near the oil and the island route. Staffed bunkers cover the roads. Minigunners and Tank Hunters are followed by Dragon Tanks, Listening Outposts, Assault Troop Crawlers and artillery. Expect airborne infantry and, on the higher settings, artillery strikes. Take out the nuclear silo before it gets another shot. *Design references [1, 2].*

**General Juhziz • Demolition** — EA’s unfinished Demolition challenge now has a working production base, a northern outpost, a minefield and multiple attack routes. Combat cycles rush the southern road while infantry, mixed armor, bomb trucks and SCUD launchers pressure the crossings. Watch for Rebel Ambush. The first SCUD Storm starts charging 90 seconds later than in the early build. The green clock holds at 5:00 until charging starts. After the intro, you have about 13:05 on Normal, 9:54 on Hard and 8:00 on Brutal before it is ready. Its damage and five-minute reload stay intact. Clearing a path can be as valuable as building another tank. *Design references [1, 2].*

**In-engine openings and music** — Watch Fai line up 24 soldiers and send them across the bridge. His battle uses the Tank challenge’s music, starting with Game_CHI_08 and rotating through 07 and 10. In the desert, a truck trips Juhziz’s ambush before his green convoy rolls past the SCUD Storm. Kassad’s Game_GLA_11 plays through the opening and loops for the battle without restarting when you take command. Both openings last about 26 seconds and use voices and music from your installation.

The new layouts and scripts include event-driven taunts, research, production, reinforcements, superweapon activation and faction-specific endings. Normal, Hard and Brutal change funds, mobilization time, team composition, attack intervals and superweapon timing. Difficulty also affects bunker occupation or trap density. Destroy the enemy’s production facilities to win. Both challengers’ victory and defeat screens now show localized remarks matched to their voice lines.

## Playable roster and restored technology

**General Leang** is selectable in Challenge and Skirmish. Her profile, selection marker, portrait and voice links are active. She keeps the boss army’s 14 construction choices, mixed roster and three superweapons. The returning missions recognize her faction. *Hidden-general reference [3].*

**Prince Kassad** can train a $600 Pathfinder at his Barracks after building both a Palace and a Black Market. Jarmen Kell can shoot one soldier inside a garrisoned building every 30 seconds while retaining his regular rifle and driver shot. Radar Vans have innate stealth with a 1.5-second activation delay. The Black Market also offers a $500 anti-infantry sniper gun for Quad Cannons at all salvage levels. These are selective changes to the playable army. *Campaign-variant reference [3].*

**Dr. Thrax** gets the campaign RPG Trooper, including its portrait, weapons and upgrade paths. Ground impacts create a small toxin cloud. Anthrax Gamma switches to the Gamma variant and increases direct damage. Air attacks keep their separate weapon. A $1,000 Black Market upgrade adds toxin payloads to Rocket Buggies. *Campaign-variant reference [3].*

**General Alexander** can buy a $500 Point Defense Drone at an EMP Patriot.

**General Juhziz** can research High-Explosive Demo Traps at the Palace for $500, doubling the base detonation damage. The button remains accessible after Demolitions research.

**General Tao** can research Weapons-Grade Uranium Shells for $2,500 at a Nuclear Missile Silo for Battlemasters and Overlords. The restored Nuclear Drop promotion enables an aircraft-delivered tactical bomb from the Command Center with a four-minute cooldown. Existing tank speed and Tank Hunters stay unchanged.

**General Kwai** gains Gattling Tank Training and Overlord Training on the promotion screen. Newly produced Gattling and Emperor tanks can start at Elite. Overlord Training appears in the second row because the first row is full. Its original rank requirement is unchanged.

## Language support

English, German, French, Italian, Korean, Spanish (Spain), Traditional Chinese, Polish and Brazilian Portuguese. The local builder merges the new text, Leang’s 112 dialogue links and missing reaction subtitles into your installed language. Audio comes from your game. Change your Steam language first, then run Play.cmd again.

## How the build works

* `install.py` selects a Steam installation and runs the build. `zh.py`, `maps.py`, `ck.py` and `csf.py` read and write the local data formats.
* `campaign.py` builds the routes, checkpoint alias, Leang compatibility and map index. `world.py` and `encounters.py` generate the two missions. `make.py` and `restore.py` generate the roster and technology changes.
* `language.py` and `locales/` supply new text. `saves.py` implements the optional checkpoint conversion. The final output is validated by reading it back. Inspect `qa/inputs.json` for the actual input archives and hashes.

## Verification and scope

The tested Windows Steam build was 17435311. The Traditional Chinese client was checked in game. The other eight language configurations were tested for archive discovery and text merging using local fixtures. They have not each had a visual review. Sound follows the installed game.

In an isolated test engine, all 270 player, stage and difficulty combinations loaded the intended map and returned the expected next stage or ending after a controlled victory. The two new encounters also passed 54 controlled loss checks. These checks cover progression. They do not measure human win rates. The standalone missions passed 12 combinations of mission, difficulty and controlled outcome without the full mod.

Test tooling was built separately with [TheSuperHackers / GeneralsGameCode](https://github.com/TheSuperHackers/GeneralsGameCode/tree/da632dab3d71924d9fd8b75f22c404bc8d4f04d4). No test engine is required or included.

## References and thanks

[1] [Pro:Gen](https://www.moddb.com/mods/progen) by DeeZire, maintained by No Life Studios. [Version 2.6, Director’s Cut](https://www.moddb.com/mods/progen/downloads/progen-v26-directors-cut-bigificated). A reference for completing both missing challenges.

[2] [Boss-AI-lysyker / Full Challenge and General Leang Patch](https://github.com/mod-for-game/mod-for-cc-generals-zero-hour/blob/master/other%20mod/%E3%80%8A%E5%91%BD%E4%BB%A4%E4%B8%8E%E5%BE%81%E6%9C%8D%EF%BC%9A%E5%B0%86%E5%86%9B%E4%B9%8B%E7%BB%9D%E5%91%BD%E6%97%B6%E5%88%BB%E3%80%8B%E5%85%A8%E6%8C%91%E6%88%98%E5%8F%8A%E5%87%8C%E5%B0%86%E5%86%9B%E8%A1%A5%E4%B8%81/%E8%AF%B4%E6%98%8E.txt) by LYSYKER. The link points to the author’s readme in a community archive. A reference for the two additional matchups and their place in the campaign.

[3] [Hidden Generals Unlocker (Map)](https://steamcommunity.com/sharedfiles/filedetails/?id=3435493084) by AGX750. A reference for the hidden Leang, Kassad and Thrax variants. The training requirements and timed garrison shot here are specific to Nine Fronts.

Our sincere thanks to DeeZire, No Life Studios, LYSYKER and AGX750 for keeping these ideas alive and showing players what was left in the game. The new encounters were scripted independently. No files, maps, scripts, artwork or translations from those projects are bundled.

[EA map sources and license](https://github.com/electronicarts/CnC_Modding_Support) • [Franchise modding guidelines](https://www.ea.com/games/command-and-conquer/news/modding-faq)

## Rights and distribution

* The engine and retail game are not part of this source kit. It reads Bridge Busters from the included base game and GC_DemolitionGeneral from Zero Hour. The Infantry encounter is an independent design. Its terrain is not claimed to be a finished, lost Infantry mission.
* See the [map source project](https://github.com/electronicarts/CnC_Modding_Support), its accompanying [license and additional terms](LICENSE.md), and the [franchise modding guidelines](https://www.ea.com/games/command-and-conquer/news/modding-faq). Keep the notices and mark any changes. No rights to retail art, recordings, translations, trademarks or third-party creations are granted here. Keep the generated game-data archive local.
* This software is provided without warranty. This kit contains the editable build sources and licensing notices. It is not a Workshop subscription or a redistributable retail game.
