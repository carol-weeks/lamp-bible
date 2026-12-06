# Time For Gold Bible App

"Thy word is a lamp unto my feet, and a light unto my path." Psalm 119:105

Time For Gold Bible App is a Bible app for blind and sighted people, for NixOS with GTK3, plus an Android version.
Every control works from the keyboard and is labelled for the Orca screen reader (and TalkBack on Android).

## What is inside

- **The whole Bible** in six translations: the King James Version and the World English Bible in English,
  plus Spanish (Reina-Valera 1909), French (Louis Segond 1910), German (Luther 1912) and Portuguese (Almeida).
  Read aloud uses a voice in the Bible's language.
- **Read aloud** with the built-in voice (espeak-ng), or with your screen reader, verse by verse.
- **Search**, **go to any verse** (type John 3:16), **bookmarks** and **highlights** in four colors.
  The **Saved Verses** tab lists them all, with a filter for bookmarks or each highlight color.
- **Today**: daily streak, 4 diamonds for every day of your streak, Verse of the Day,
  Daily Biblical Quote, devotionals and a daily 4 question quiz on what you read that day.
- **Devotionals**: 31 daily devotionals written for Time For Gold Bible App, reshuffled every month and paired with a
  different verse and question each day; devotionals on 12 topics; Psalm and Proverb of the day;
  four reading plans.
- **My House**: spend diamonds on rooms and furniture, and design your own avatar. Every picture has a spoken
  description. Earn 4 diamonds a day for your streak, and 1 for every game round with 6 out of 10 or better.
- **Music**: 26 classic hymns with the story behind each one, gospel music of all kinds, and gospel music in
  24 languages. Music opens on YouTube; no recordings or song words are copied into the app.
- **People and progress**: progress saves by itself. Each person can have their own profile, and backups move
  progress between the computer and the phone.
- All four advanced trivia packs are open to everyone.
- **Bible Dictionary**: Easton's Bible Dictionary, almost 4,000 entries.
- **Games**: Bible Trivia, Who Said It, True or False, Fill in the Verse, Which Book, Books of the Bible,
  Word Scramble, Anagrams, Guess the Word, and Today's Reading Quiz.
- **Kids Corner**: 15 Bible stories and 10 lessons about God for kids, each with a short multiple choice
  questionnaire, a Kids Bible Quiz, and a button that opens VeggieTales videos on YouTube.
- Text size, dark and high contrast colors, and sound effects.

## Keys

Control+1 to 9 and 0 switch tabs (Today, Read, Search, Dictionary, Saved Verses, Games, Kids, Music, My House,
Settings). Control+Page Down and Control+Page Up move to the next and previous tab.
Control+L go to a verse. Control+F search. Control+K dictionary. F5 read aloud or pause. Escape stop.
Underlined links open your web browser: press Enter or Space on a link.
Control+D bookmark. Control+H highlight. Alt+N and Alt+P next and previous chapter. F1 help.

## Build and run

    nix-build && ./result/bin/lamp-bible
    nix-shell --run "python3 test_logic.py"     # checks

Android: the phone app is in `mobile/`. `mobile/www` is the app itself and `mobile/android` wraps it for
Android with TalkBack and the phone's voice. Build it with `cd mobile/android && nix-shell sdk.nix --run ./build.sh`.
After changing `lamp_data.py`, run `python3 mobile/tools/export_data.py` to update the phone's data.

## Bible texts and sources

- King James Version, World English Bible, Reina-Valera 1909, Louis Segond 1910, Luther 1912 and Almeida:
  public domain, from eBible.org.
- Easton's Bible Dictionary (1897): public domain, from the Christian Classics Ethereal Library.
- The New King James Version and Our Daily Bread devotionals are copyrighted, so they are not included.
  Time For Gold Bible App's devotionals, kids stories, questions and reflections were written for this app.
  VeggieTales belongs to its owners; Time For Gold Bible App only opens a YouTube search for it.

## License

Time For Gold Bible App's code and its own writing are licensed under the GNU Affero General Public License,
version 3 or later (AGPL-3.0). See LICENSE. The Bible texts and dictionary are in the public domain.

## Voices

The desktop app can speak with any English voice in Speech Dispatcher (such as OpenEVV and RHVoice) or
with classic eSpeak. Choose one in the "Voice for all my apps" list. Your choice works in all the apps.
