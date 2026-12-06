# Lamp Bible

"Thy word is a lamp unto my feet, and a light unto my path." Psalm 119:105

Lamp Bible is a Bible app for blind and sighted people, for NixOS with GTK3, plus an Android version.
Every control works from the keyboard and is labelled for the Orca screen reader (and TalkBack on Android).

## What is inside

- **The whole Bible** in two translations: the King James Version and the World English Bible.
- **Read aloud** with the built-in voice (espeak-ng), or with your screen reader, verse by verse.
- **Search**, **go to any verse** (type John 3:16), **bookmarks** and **highlights** in four colors.
  The **Saved Verses** tab lists them all, with a filter for bookmarks or each highlight color.
- **Today**: daily streak, 4 diamonds for every day of your streak, Verse of the Day,
  Daily Biblical Quote, devotionals and a daily 4 question quiz on what you read that day.
- **Devotionals**: 31 daily devotionals written for Lamp Bible, reshuffled every month and paired with a
  different verse and question each day; devotionals on 12 topics; Psalm and Proverb of the day;
  four reading plans.
- **Rewards**: spend diamonds to unlock four advanced trivia packs.
- **Bible Dictionary**: Easton's Bible Dictionary, almost 4,000 entries.
- **Games**: Bible Trivia, Who Said It, True or False, Fill in the Verse, Which Book, Books of the Bible,
  Word Scramble, Anagrams, Guess the Word, and Today's Reading Quiz.
- **Kids Corner**: 15 Bible stories and 10 lessons about God for kids, each with a short multiple choice
  questionnaire, a Kids Bible Quiz, and a button that opens VeggieTales videos on YouTube.
- Text size, dark and high contrast colors, and sound effects.

## Keys

Control+1 to 8 switch tabs (Today, Read, Search, Dictionary, Saved Verses, Games, Kids, Settings).
Control+L go to a verse. Control+F search. Control+K dictionary. F5 read aloud or pause. Escape stop.
Control+D bookmark. Control+H highlight. Alt+N and Alt+P next and previous chapter. F1 help.

## Build and run

    nix-build && ./result/bin/lamp-bible
    nix-shell --run "python3 test_logic.py"     # checks

Android: see `mobile/`.

## Bible texts and sources

- King James Version and World English Bible: public domain, from eBible.org.
- Easton's Bible Dictionary (1897): public domain, from the Christian Classics Ethereal Library.
- The New King James Version and Our Daily Bread devotionals are copyrighted, so they are not included.
  Lamp Bible's devotionals, kids stories, questions and reflections were written for this app.
  VeggieTales belongs to its owners; Lamp Bible only opens a YouTube search for it.

## License

Lamp Bible's code and its own writing are licensed under the GNU Affero General Public License,
version 3 or later (AGPL-3.0). See LICENSE. The Bible texts and dictionary are in the public domain.
