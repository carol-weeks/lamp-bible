"""Game content for Time For Gold Bible App: trivia, quotes, true or false, word lists and well-known verses.

Every question gives a Bible reference so players can look the answer up.
"""

# (question, correct answer, three wrong answers, reference, testament "OT" or "NT")
TRIVIA = [
    # ---- Old Testament ----
    ("What did God create on the first day?", "Light", ["The animals", "The sun and moon", "Man"], "Genesis 1:3-5", "OT"),
    ("On which day did God rest from all his work?", "The seventh day", ["The first day", "The sixth day", "The third day"], "Genesis 2:2", "OT"),
    ("Who was the first man?", "Adam", ["Abel", "Noah", "Seth"], "Genesis 2:19-20", "OT"),
    ("What was the name of the garden where Adam and Eve lived?", "Eden", ["Gethsemane", "Goshen", "Babylon"], "Genesis 2:8", "OT"),
    ("Who killed his brother Abel?", "Cain", ["Seth", "Esau", "Lamech"], "Genesis 4:8", "OT"),
    ("Who built the ark?", "Noah", ["Moses", "Abraham", "Enoch"], "Genesis 6:14", "OT"),
    ("How many days and nights did it rain in the flood?", "40", ["7", "12", "100"], "Genesis 7:12", "OT"),
    ("What was the sign of God's promise never again to destroy the earth by a flood?", "A rainbow", ["A dove", "A star", "An olive tree"], "Genesis 9:13", "OT"),
    ("According to Genesis, who lived the longest, 969 years?", "Methuselah", ["Adam", "Noah", "Enoch"], "Genesis 5:27", "OT"),
    ("Who walked with God and was taken by God without dying?", "Enoch", ["Lamech", "Seth", "Jared"], "Genesis 5:24", "OT"),
    ("What tower did people build so its top would reach to heaven?", "The tower of Babel", ["The tower of Siloam", "The tower of David", "The tower of Jericho"], "Genesis 11:4-9", "OT"),
    ("Who was the father of Isaac?", "Abraham", ["Jacob", "Lot", "Laban"], "Genesis 21:3", "OT"),
    ("What was the name of Abraham's wife?", "Sarah", ["Rebekah", "Rachel", "Leah"], "Genesis 17:15", "OT"),
    ("How old was Abraham when Isaac was born?", "100", ["75", "50", "120"], "Genesis 21:5", "OT"),
    ("Who was Abraham's nephew who escaped from Sodom?", "Lot", ["Laban", "Ishmael", "Nahor"], "Genesis 19:15-16", "OT"),
    ("What happened to Lot's wife when she looked back?", "She became a pillar of salt", ["She went blind", "She turned to stone", "She was struck by lightning"], "Genesis 19:26", "OT"),
    ("Who was the wife of Isaac?", "Rebekah", ["Rachel", "Sarah", "Leah"], "Genesis 24:67", "OT"),
    ("Who sold his birthright for a meal of stew?", "Esau", ["Jacob", "Reuben", "Ishmael"], "Genesis 25:29-34", "OT"),
    ("Who dreamed of a ladder reaching up to heaven?", "Jacob", ["Joseph", "Abraham", "Daniel"], "Genesis 28:12", "OT"),
    ("What new name did God give to Jacob?", "Israel", ["Abraham", "Judah", "Peter"], "Genesis 32:28", "OT"),
    ("How many sons did Jacob have?", "12", ["10", "7", "14"], "Genesis 35:22", "OT"),
    ("Which son of Jacob was given a coat of many colors?", "Joseph", ["Benjamin", "Judah", "Levi"], "Genesis 37:3", "OT"),
    ("Joseph's brothers sold him to traders who took him to which land?", "Egypt", ["Assyria", "Babylon", "Moab"], "Genesis 37:28", "OT"),
    ("Who led the Israelites out of Egypt?", "Moses", ["Joshua", "Aaron", "Abraham"], "Exodus 12:51", "OT"),
    ("What did Moses see that burned with fire but was not burned up?", "A bush", ["A tree", "An altar", "A mountain"], "Exodus 3:2", "OT"),
    ("Who was Moses' brother?", "Aaron", ["Joshua", "Caleb", "Hur"], "Exodus 4:14", "OT"),
    ("How many plagues did God send on Egypt?", "10", ["7", "12", "3"], "Exodus 7 to 12", "OT"),
    ("What was the last plague on Egypt?", "The death of the firstborn", ["Frogs", "Darkness", "Locusts"], "Exodus 12:29", "OT"),
    ("Which sea did God part so the Israelites could cross on dry ground?", "The Red Sea", ["The Dead Sea", "The Sea of Galilee", "The Great Sea"], "Exodus 14 and 15:4", "OT"),
    ("What bread from heaven did God give the Israelites in the wilderness?", "Manna", ["Figs", "Honey cakes", "Barley loaves"], "Exodus 16:31", "OT"),
    ("On which mountain did Moses receive the Ten Commandments?", "Mount Sinai", ["Mount Carmel", "Mount Ararat", "Mount Zion"], "Exodus 19:20 and 31:18", "OT"),
    ("What idol did Aaron make while Moses was on the mountain?", "A golden calf", ["A silver lamb", "A bronze bull", "A golden eagle"], "Exodus 32:4", "OT"),
    ("How many years did the Israelites wander in the wilderness?", "40", ["7", "20", "70"], "Numbers 14:33", "OT"),
    ("Whose donkey spoke to him?", "Balaam's", ["Abraham's", "Samson's", "Saul's"], "Numbers 22:28", "OT"),
    ("Who led Israel into the promised land after Moses died?", "Joshua", ["Caleb", "Aaron", "Gideon"], "Joshua 1:1-2", "OT"),
    ("Whose walls fell down after Israel marched around the city?", "Jericho", ["Ai", "Jerusalem", "Nineveh"], "Joshua 6:20", "OT"),
    ("Who hid the Israelite spies in Jericho?", "Rahab", ["Ruth", "Deborah", "Delilah"], "Joshua 2:1-6", "OT"),
    ("Which prophetess judged Israel while sitting under a palm tree?", "Deborah", ["Miriam", "Hannah", "Huldah"], "Judges 4:4-5", "OT"),
    ("Gideon's army was cut down to how many men?", "300", ["1,000", "12", "3,000"], "Judges 7:7", "OT"),
    ("What did Gideon use to ask God for a sign?", "A fleece of wool", ["A staff", "A clay jar", "A stone"], "Judges 6:37", "OT"),
    ("Which judge had great strength as long as his hair was not cut?", "Samson", ["Gideon", "Samuel", "Ehud"], "Judges 16:17", "OT"),
    ("Who betrayed Samson to the Philistines?", "Delilah", ["Jezebel", "Rahab", "Michal"], "Judges 16:18", "OT"),
    ("Whom did Ruth marry?", "Boaz", ["Obed", "Elimelech", "Jesse"], "Ruth 4:13", "OT"),
    ("Ruth came from which country?", "Moab", ["Egypt", "Edom", "Philistia"], "Ruth 1:4", "OT"),
    ("Who was the mother of Samuel?", "Hannah", ["Sarah", "Elizabeth", "Naomi"], "1 Samuel 1:20", "OT"),
    ("Which priest raised the boy Samuel in the house of the Lord?", "Eli", ["Aaron", "Zadok", "Melchizedek"], "1 Samuel 3:1", "OT"),
    ("Who was the first king of Israel?", "Saul", ["David", "Solomon", "Samuel"], "1 Samuel 10:1", "OT"),
    ("Which prophet anointed David to be king?", "Samuel", ["Nathan", "Elijah", "Isaiah"], "1 Samuel 16:13", "OT"),
    ("Who was David's father?", "Jesse", ["Obed", "Boaz", "Saul"], "1 Samuel 16:18-19", "OT"),
    ("Who killed the giant Goliath?", "David", ["Saul", "Jonathan", "Samson"], "1 Samuel 17:50", "OT"),
    ("How many smooth stones did David choose from the brook?", "5", ["1", "3", "7"], "1 Samuel 17:40", "OT"),
    ("Goliath came from which Philistine city?", "Gath", ["Gaza", "Ashdod", "Ekron"], "1 Samuel 17:4", "OT"),
    ("Which instrument did David play for King Saul?", "A harp", ["A trumpet", "A drum", "A flute"], "1 Samuel 16:23", "OT"),
    ("Who was David's close friend, the son of King Saul?", "Jonathan", ["Absalom", "Abner", "Joab"], "1 Samuel 18:1", "OT"),
    ("Which prophet told King David, 'Thou art the man'?", "Nathan", ["Samuel", "Gad", "Elijah"], "2 Samuel 12:7", "OT"),
    ("Which king asked God for wisdom and became famous for it?", "Solomon", ["David", "Hezekiah", "Saul"], "1 Kings 3:9-12", "OT"),
    ("Who built the first temple in Jerusalem?", "Solomon", ["David", "Ezra", "Herod"], "1 Kings 6:1", "OT"),
    ("Which queen came to test Solomon with hard questions?", "The queen of Sheba", ["Queen Esther", "Queen Jezebel", "Queen Vashti"], "1 Kings 10:1", "OT"),
    ("Which prophet was fed by ravens near a brook?", "Elijah", ["Elisha", "Jonah", "Jeremiah"], "1 Kings 17:4-6", "OT"),
    ("On which mountain did Elijah challenge the prophets of Baal?", "Mount Carmel", ["Mount Sinai", "Mount of Olives", "Mount Hermon"], "1 Kings 18:19-20", "OT"),
    ("How was Elijah taken up into heaven?", "By a whirlwind", ["On a cloud", "By a ladder", "On a white horse"], "2 Kings 2:11", "OT"),
    ("Who received a double portion of Elijah's spirit?", "Elisha", ["Gehazi", "Jehu", "Obadiah"], "2 Kings 2:9-15", "OT"),
    ("Which Syrian army captain was healed of leprosy by washing in the Jordan seven times?", "Naaman", ["Hazael", "Ben-hadad", "Sisera"], "2 Kings 5:14", "OT"),
    ("Who rebuilt the walls of Jerusalem after the exile?", "Nehemiah", ["Ezra", "Zerubbabel", "Haggai"], "Nehemiah 2:17 and 6:15", "OT"),
    ("Which Jewish queen saved her people from Haman's plot?", "Esther", ["Vashti", "Ruth", "Jezebel"], "Esther 7:3", "OT"),
    ("Who was the cousin who raised Esther?", "Mordecai", ["Haman", "Ezra", "Ahasuerus"], "Esther 2:7", "OT"),
    ("Who lost his children, wealth and health but stayed faithful to God?", "Job", ["Jonah", "Joel", "Jacob"], "Job 1 and 2", "OT"),
    ("Which book of the Bible has the most chapters?", "Psalms", ["Isaiah", "Genesis", "Jeremiah"], "Psalms has 150 chapters", "OT"),
    ("Who wrote many of the Psalms?", "David", ["Moses", "Solomon", "Isaiah"], "Psalm 23, Psalm 51 and many more", "OT"),
    ("Which prophet saw a vision of a valley of dry bones?", "Ezekiel", ["Isaiah", "Daniel", "Hosea"], "Ezekiel 37:1", "OT"),
    ("Which prophet was swallowed by a great fish?", "Jonah", ["Elijah", "Micah", "Amos"], "Jonah 1:17", "OT"),
    ("Which city was Jonah sent to warn?", "Nineveh", ["Babylon", "Tarshish", "Jericho"], "Jonah 1:2", "OT"),
    ("Who was thrown into a den of lions for praying to God?", "Daniel", ["Shadrach", "Jeremiah", "Ezekiel"], "Daniel 6:16", "OT"),
    ("Shadrach, Meshach and who else were thrown into the fiery furnace?", "Abednego", ["Belteshazzar", "Ashpenaz", "Azariah"], "Daniel 3:20", "OT"),
    ("Which king saw a hand writing on the wall at his feast?", "Belshazzar", ["Nebuchadnezzar", "Darius", "Cyrus"], "Daniel 5:5", "OT"),
    ("Which king of Babylon threw three young men into a fiery furnace?", "Nebuchadnezzar", ["Belshazzar", "Darius", "Pharaoh"], "Daniel 3:19-20", "OT"),
    ("What is the first book of the Bible?", "Genesis", ["Exodus", "Matthew", "Job"], "Genesis 1:1", "OT"),
    ("What is the last book of the Old Testament?", "Malachi", ["Zechariah", "Revelation", "Daniel"], "Malachi", "OT"),
    ("How many books are in the Old Testament?", "39", ["27", "66", "40"], "Genesis to Malachi", "OT"),
    ("How many years did Jacob work in all to marry Rachel?", "14", ["7", "20", "3"], "Genesis 29:20-30", "OT"),
    ("Who was Moses' sister, who led the women in song after crossing the sea?", "Miriam", ["Zipporah", "Deborah", "Jochebed"], "Exodus 15:20", "OT"),
    ("Which queen of Israel persecuted the prophet Elijah?", "Jezebel", ["Athaliah", "Esther", "Michal"], "1 Kings 19:1-2", "OT"),
    # ---- New Testament ----
    ("In which town was Jesus born?", "Bethlehem", ["Nazareth", "Jerusalem", "Capernaum"], "Matthew 2:1", "NT"),
    ("In which town did Jesus grow up?", "Nazareth", ["Bethlehem", "Jericho", "Bethany"], "Matthew 2:23", "NT"),
    ("Who was the mother of Jesus?", "Mary", ["Elizabeth", "Martha", "Anna"], "Matthew 1:18", "NT"),
    ("Which king tried to kill the baby Jesus?", "Herod", ["Pilate", "Caesar Augustus", "Agrippa"], "Matthew 2:16", "NT"),
    ("What gifts did the wise men bring to Jesus?", "Gold, frankincense and myrrh", ["Silver, spices and oil", "Bread, wine and fish", "Lambs, doves and grain"], "Matthew 2:11", "NT"),
    ("Who baptized Jesus?", "John the Baptist", ["Peter", "Andrew", "Nicodemus"], "Matthew 3:13", "NT"),
    ("In which river was Jesus baptized?", "The Jordan", ["The Nile", "The Euphrates", "The Tigris"], "Mark 1:9", "NT"),
    ("What did John the Baptist eat?", "Locusts and wild honey", ["Fish and bread", "Figs and dates", "Manna and quail"], "Matthew 3:4", "NT"),
    ("Who was the father of John the Baptist?", "Zechariah, also called Zacharias", ["Joseph", "Simeon", "Zebedee"], "Luke 1:13", "NT"),
    ("How many days did Jesus fast in the wilderness?", "40", ["7", "3", "12"], "Matthew 4:2", "NT"),
    ("How many disciples, or apostles, did Jesus choose?", "12", ["7", "10", "70"], "Mark 3:14", "NT"),
    ("What was the work of Peter and Andrew before they followed Jesus?", "Fishermen", ["Tax collectors", "Carpenters", "Shepherds"], "Matthew 4:18", "NT"),
    ("What was Matthew's job before he followed Jesus?", "Tax collector", ["Fisherman", "Tentmaker", "Doctor"], "Matthew 9:9 and 10:3", "NT"),
    ("What was the first miracle of Jesus in the Gospel of John?", "Turning water into wine", ["Walking on water", "Feeding 5,000", "Raising Lazarus"], "John 2:11", "NT"),
    ("In which town did Jesus turn water into wine at a wedding?", "Cana", ["Nain", "Bethany", "Jericho"], "John 2:1-11", "NT"),
    ("With five loaves and two fish, Jesus fed about how many men?", "5,000", ["500", "1,000", "12,000"], "Matthew 14:21", "NT"),
    ("Which disciple walked on the water toward Jesus?", "Peter", ["John", "Thomas", "James"], "Matthew 14:29", "NT"),
    ("Whom did Jesus raise from the dead after four days in the tomb?", "Lazarus", ["Jairus", "Stephen", "Dorcas"], "John 11:39-44", "NT"),
    ("Who was the sister of Mary and Lazarus?", "Martha", ["Salome", "Joanna", "Susanna"], "John 11:1-5", "NT"),
    ("Which short tax collector climbed a sycamore tree to see Jesus?", "Zacchaeus", ["Matthew", "Nicodemus", "Bartimaeus"], "Luke 19:2-4", "NT"),
    ("Which Pharisee came to Jesus by night?", "Nicodemus", ["Gamaliel", "Caiaphas", "Simon"], "John 3:1-2", "NT"),
    ("Which blind beggar near Jericho was healed by Jesus?", "Bartimaeus", ["Malchus", "Zacchaeus", "Lazarus"], "Mark 10:46-52", "NT"),
    ("In the parable, who stopped to help the man beaten by robbers?", "A Samaritan", ["A priest", "A Levite", "A Pharisee"], "Luke 10:33", "NT"),
    ("In the parable of the prodigal son, which animals did the son feed?", "Pigs", ["Sheep", "Goats", "Camels"], "Luke 15:15", "NT"),
    ("In Jesus' parable, which tiny seed grows into a great plant?", "A mustard seed", ["A fig seed", "A grain of wheat", "An olive pit"], "Matthew 13:31-32", "NT"),
    ("How many lepers did Jesus heal when only one came back to thank him?", "10", ["2", "7", "12"], "Luke 17:12-17", "NT"),
    ("What animal did Jesus ride into Jerusalem?", "A donkey", ["A horse", "A camel", "A mule"], "Matthew 21:2-7", "NT"),
    ("Who betrayed Jesus?", "Judas Iscariot", ["Peter", "Thomas", "Barabbas"], "Matthew 26:14-16", "NT"),
    ("For how many pieces of silver did Judas betray Jesus?", "30", ["10", "40", "100"], "Matthew 26:15", "NT"),
    ("Which disciple denied knowing Jesus three times?", "Peter", ["John", "Judas", "Thomas"], "Matthew 26:69-75", "NT"),
    ("Which Roman governor sentenced Jesus to be crucified?", "Pontius Pilate", ["Herod", "Felix", "Festus"], "Matthew 27:26", "NT"),
    ("Which prisoner did the crowd ask to be released instead of Jesus?", "Barabbas", ["Silas", "Onesimus", "Malchus"], "Matthew 27:21", "NT"),
    ("Who was made to carry the cross of Jesus?", "Simon of Cyrene", ["Simon Peter", "Joseph of Arimathea", "John"], "Mark 15:21", "NT"),
    ("What was the name of the place where Jesus was crucified?", "Golgotha", ["Gethsemane", "Bethany", "Emmaus"], "John 19:17", "NT"),
    ("Who asked Pilate for the body of Jesus and laid it in his own tomb?", "Joseph of Arimathea", ["Barnabas", "Peter", "Lazarus"], "Matthew 27:57-60", "NT"),
    ("On which day did Jesus rise from the dead?", "The third day", ["The first day", "The seventh day", "The fortieth day"], "Luke 24:7", "NT"),
    ("Who was the first to see Jesus after he rose, according to Mark 16:9?", "Mary Magdalene", ["Peter", "John", "Mary the mother of Jesus"], "Mark 16:9", "NT"),
    ("Which disciple would not believe until he saw the wounds of Jesus?", "Thomas", ["Philip", "Andrew", "Bartholomew"], "John 20:24-28", "NT"),
    ("Who was chosen to replace Judas as an apostle?", "Matthias", ["Paul", "Barnabas", "Stephen"], "Acts 1:26", "NT"),
    ("What came upon the disciples on the day of Pentecost?", "The Holy Spirit", ["A great earthquake", "A plague", "A flood"], "Acts 2:1-4", "NT"),
    ("Who was the first Christian martyr, stoned for his faith?", "Stephen", ["James", "Paul", "Barnabas"], "Acts 7:59-60", "NT"),
    ("What was the apostle Paul's name before he was called Paul?", "Saul", ["Simon", "Silas", "Stephen"], "Acts 13:9", "NT"),
    ("On the road to which city was Saul blinded by a light from heaven?", "Damascus", ["Jerusalem", "Rome", "Antioch"], "Acts 9:3", "NT"),
    ("Who went with Paul on his first missionary journey?", "Barnabas", ["Luke", "Timothy", "Titus"], "Acts 13:2", "NT"),
    ("Who was in prison with Paul when an earthquake opened the doors?", "Silas", ["Barnabas", "Peter", "Mark"], "Acts 16:25-26", "NT"),
    ("Which Roman centurion sent for Peter and believed, in Acts 10?", "Cornelius", ["Julius", "Claudius", "Felix"], "Acts 10:1", "NT"),
    ("Which young man fell asleep and fell from a window while Paul preached?", "Eutychus", ["Timothy", "Tychicus", "Mark"], "Acts 20:9", "NT"),
    ("On which island was Paul shipwrecked?", "Malta, called Melita", ["Cyprus", "Crete", "Patmos"], "Acts 28:1", "NT"),
    ("Who were the tentmakers that Paul lived and worked with?", "Aquila and Priscilla", ["Ananias and Sapphira", "Mary and Martha", "Lois and Eunice"], "Acts 18:2-3", "NT"),
    ("Which couple lied about the price of their land?", "Ananias and Sapphira", ["Aquila and Priscilla", "Zacharias and Elizabeth", "Abraham and Sarah"], "Acts 5:1-10", "NT"),
    ("Who is called 'the beloved physician'?", "Luke", ["Mark", "Titus", "Demas"], "Colossians 4:14", "NT"),
    ("What was the name of Timothy's grandmother?", "Lois", ["Eunice", "Lydia", "Dorcas"], "2 Timothy 1:5", "NT"),
    ("Paul wrote to Philemon about which runaway servant?", "Onesimus", ["Onesiphorus", "Epaphras", "Tychicus"], "Philemon 1:10", "NT"),
    ("Which of these is a fruit of the Spirit?", "Joy", ["Wealth", "Fame", "Power"], "Galatians 5:22-23", "NT"),
    ("On which island was John when he received the Revelation?", "Patmos", ["Malta", "Cyprus", "Crete"], "Revelation 1:9", "NT"),
    ("What is the last book of the Bible?", "Revelation", ["Jude", "Malachi", "Acts"], "Revelation", "NT"),
    ("How many books are in the New Testament?", "27", ["39", "66", "12"], "Matthew to Revelation", "NT"),
    ("How many books are in the whole Bible?", "66", ["39", "27", "73"], "39 plus 27", "NT"),
    ("Which woman from Thyatira sold purple cloth and believed Paul's message?", "Lydia", ["Dorcas", "Priscilla", "Phoebe"], "Acts 16:14", "NT"),
    ("Which disciple saw a vision of a sheet full of animals let down from heaven?", "Peter", ["Paul", "John", "Philip"], "Acts 10:9-16", "NT"),
]

# (quote, speaker, reference). Wrong answers are drawn from the other speakers.
WHO_SAID = [
    ("Am I my brother's keeper?", "Cain", "Genesis 4:9"),
    ("God will provide himself a lamb.", "Abraham", "Genesis 22:8"),
    ("Ye thought evil against me; but God meant it unto good.", "Joseph", "Genesis 50:20"),
    ("Let my people go.", "Moses", "Exodus 5:1"),
    ("As for me and my house, we will serve the LORD.", "Joshua", "Joshua 24:15"),
    ("Whither thou goest, I will go; thy people shall be my people, and thy God my God.", "Ruth", "Ruth 1:16"),
    ("Speak; for thy servant heareth.", "Samuel", "1 Samuel 3:10"),
    ("Thou comest to me with a sword, but I come to thee in the name of the LORD of hosts.", "David", "1 Samuel 17:45"),
    ("Thou art the man.", "Nathan", "2 Samuel 12:7"),
    ("How long halt ye between two opinions?", "Elijah", "1 Kings 18:21"),
    ("Who knoweth whether thou art come to the kingdom for such a time as this?", "Mordecai", "Esther 4:14"),
    ("If I perish, I perish.", "Esther", "Esther 4:16"),
    ("The LORD gave, and the LORD hath taken away; blessed be the name of the LORD.", "Job", "Job 1:21"),
    ("Vanity of vanities; all is vanity.", "The Preacher of Ecclesiastes", "Ecclesiastes 1:2"),
    ("Here am I; send me.", "Isaiah", "Isaiah 6:8"),
    ("Behold the Lamb of God, which taketh away the sin of the world.", "John the Baptist", "John 1:29"),
    ("Behold the handmaid of the Lord; be it unto me according to thy word.", "Mary, the mother of Jesus", "Luke 1:38"),
    ("Thou art the Christ, the Son of the living God.", "Peter", "Matthew 16:16"),
    ("Lord, I believe; help thou mine unbelief.", "The father of a sick boy", "Mark 9:24"),
    ("One thing I know, that, whereas I was blind, now I see.", "The man born blind", "John 9:25"),
    ("I am the way, the truth, and the life.", "Jesus", "John 14:6"),
    ("What is truth?", "Pontius Pilate", "John 18:38"),
    ("Give me here John Baptist's head in a charger.", "The daughter of Herodias", "Matthew 14:8"),
    ("Truly this was the Son of God.", "The centurion at the cross", "Matthew 27:54"),
    ("Lord, remember me when thou comest into thy kingdom.", "The thief on the cross", "Luke 23:42"),
    ("My Lord and my God.", "Thomas", "John 20:28"),
    ("Sirs, what must I do to be saved?", "The jailer at Philippi", "Acts 16:30"),
    ("Almost thou persuadest me to be a Christian.", "King Agrippa", "Acts 26:28"),
    ("I have fought a good fight, I have finished my course, I have kept the faith.", "Paul", "2 Timothy 4:7"),
    ("I know that my redeemer liveth.", "Job", "Job 19:25"),
    ("O my son Absalom, my son, my son Absalom!", "David", "2 Samuel 18:33"),
    ("Silver and gold have I none; but such as I have give I thee.", "Peter", "Acts 3:6"),
    ("Behold, to obey is better than sacrifice.", "Samuel", "1 Samuel 15:22"),
    ("Woe is me! for I am undone.", "Isaiah", "Isaiah 6:5"),
    ("Lord, thou knowest all things; thou knowest that I love thee.", "Peter", "John 21:17"),
    ("We have found the Messias, which is, being interpreted, the Christ.", "Andrew", "John 1:41"),
    ("Can there any good thing come out of Nazareth?", "Nathanael", "John 1:46"),
    ("Is any thing too hard for the LORD?", "The LORD, speaking to Abraham", "Genesis 18:14"),
]

# (statement, true or false, explanation)
TRUE_FALSE = [
    ("Noah took more than one pair of each clean animal into the ark.", True, "Genesis 7:2 says the clean beasts went in by sevens, and the unclean by two."),
    ("Moses led the Israelites into the promised land.", False, "Moses saw the land but did not enter it. Joshua led them in. Deuteronomy 34:4."),
    ("David was the youngest son of Jesse.", True, "1 Samuel 16:11 and 17:14."),
    ("Samson killed a lion with his bare hands.", True, "Judges 14:6."),
    ("Paul was one of the original twelve disciples.", False, "Paul, once called Saul, was called later on the road to Damascus. Acts 9."),
    ("Jesus was born in Nazareth.", False, "Jesus was born in Bethlehem and grew up in Nazareth. Matthew 2:1 and 2:23."),
    ("Peter was a fisherman.", True, "Matthew 4:18."),
    ("The book of Genesis says Eve ate an apple.", False, "Genesis 3:6 only says fruit. It does not name an apple."),
    ("Methuselah lived 969 years.", True, "Genesis 5:27."),
    ("Goliath came from the city of Gath.", True, "1 Samuel 17:4."),
    ("Daniel was thrown into a fiery furnace.", False, "Daniel was thrown into a den of lions. His three friends were put in the furnace. Daniel 3 and 6."),
    ("Elijah went up to heaven by a whirlwind.", True, "2 Kings 2:11."),
    ("The New Testament has 27 books.", True, "Matthew to Revelation is 27 books."),
    ("Psalms has more chapters than any other book of the Bible.", True, "Psalms has 150 chapters."),
    ("Jesus' first miracle in the Gospel of John was raising Lazarus.", False, "It was turning water into wine at Cana. John 2:11."),
    ("Matthew was a tax collector.", True, "Matthew 9:9 and 10:3."),
    ("Zacchaeus climbed a fig tree to see Jesus.", False, "He climbed a sycamore tree. Luke 19:4."),
    ("The Ten Commandments were written on tablets of stone.", True, "Exodus 31:18."),
    ("Ruth came from the land of Moab.", True, "Ruth 1:4."),
    ("Solomon asked God for great riches.", False, "Solomon asked for an understanding heart, and God also gave him riches. 1 Kings 3:9-13."),
    ("Saul was the second king of Israel.", False, "Saul was the first king. David was the second."),
    ("Lazarus had been in the tomb four days when Jesus raised him.", True, "John 11:39."),
    ("Thomas was the disciple who betrayed Jesus.", False, "Judas Iscariot betrayed Jesus. Matthew 26:14-16."),
    ("John the Baptist ate locusts and wild honey.", True, "Matthew 3:4."),
    ("Paul was shipwrecked on the island of Malta.", True, "Acts 28:1 calls it Melita."),
    ("The Israelites wandered in the wilderness for 40 years.", True, "Numbers 14:33."),
    ("God sent seven plagues on Egypt.", False, "There were ten plagues. Exodus 7 to 12."),
    ("Jesus fed 5,000 men with five loaves and two fish.", True, "Matthew 14:17-21."),
    ("Joseph's coat of many colors was a gift from his mother.", False, "His father Israel, also called Jacob, made it. Genesis 37:3."),
    ("Cain was the firstborn son of Adam and Eve.", True, "Genesis 4:1."),
    ("Gideon laid out a fleece to ask God for a sign.", True, "Judges 6:37."),
    ("Barnabas was the first Christian martyr.", False, "Stephen was. Acts 7:59-60."),
    ("Revelation is a book of the Old Testament.", False, "Revelation is the last book of the New Testament."),
    ("Samuel anointed David as king.", True, "1 Samuel 16:13."),
    ("Nehemiah led the rebuilding of Jerusalem's walls.", True, "Nehemiah 6:15."),
    ("Jonah was sent to preach to the city of Nineveh.", True, "Jonah 1:2."),
    ("Abraham's wife was named Rebekah.", False, "Abraham's wife was Sarah. Rebekah was Isaac's wife."),
    ("Jesus was baptized in the Jordan River.", True, "Mark 1:9."),
    ("Judas betrayed Jesus for 50 pieces of silver.", False, "It was 30 pieces of silver. Matthew 26:15."),
    ("Mary Magdalene was the first to see Jesus after he rose, in Mark's Gospel.", True, "Mark 16:9."),
]

# Words for Word Scramble and Guess the Word: (word, hint)
WORDS = [(w, "A person in the Bible") for w in (
    "ABRAHAM MOSES DAVID SOLOMON ELIJAH ELISHA DANIEL JONAH ESTHER RUTH NAOMI SAMUEL SAMSON "
    "DELILAH GIDEON DEBORAH JOSHUA NOAH ISAAC JACOB JOSEPH BENJAMIN AARON MIRIAM SARAH REBEKAH "
    "RACHEL LEAH ISAIAH JEREMIAH EZEKIEL NEHEMIAH GOLIATH JONATHAN HANNAH BOAZ PETER ANDREW JAMES "
    "JOHN MATTHEW THOMAS PHILIP JUDAS PAUL BARNABAS TIMOTHY STEPHEN LAZARUS MARTHA ZACCHAEUS "
    "NICODEMUS PILATE HEROD MARY ELIZABETH SILAS LYDIA CORNELIUS METHUSELAH ENOCH ESAU CAIN ABEL "
    "ADAM EVE MORDECAI JEZEBEL RAHAB BARTIMAEUS MATTHIAS NATHAN JESSE").split()]
WORDS += [(w, "A place in the Bible") for w in (
    "BETHLEHEM NAZARETH JERUSALEM JERICHO EGYPT BABYLON NINEVEH GALILEE JORDAN EDEN SINAI CANAAN "
    "DAMASCUS CAPERNAUM BETHANY SAMARIA GOLGOTHA PATMOS CORINTH EPHESUS ROME ANTIOCH GETHSEMANE "
    "CARMEL GOSHEN MOAB SODOM ARARAT HEBRON ZION CANA BABEL").split()]
WORDS += [(w, "A Bible word or thing") for w in (
    "ARK MANNA TABERNACLE TEMPLE COVENANT PSALM PROPHET DISCIPLE APOSTLE PARABLE MIRACLE GOSPEL "
    "BAPTISM SABBATH PASSOVER PENTECOST RESURRECTION SALVATION GRACE FAITH HOPE CHARITY PRAYER "
    "ANGEL SHEPHERD LAMB MANGER FRANKINCENSE MYRRH CROSS TOMB RAINBOW SERPENT SLING HARP TRUMPET "
    "SCROLL ALTAR SACRIFICE BLESSING COMMANDMENT REDEEMER KINGDOM HEAVEN HOSANNA AMEN LOCUSTS "
    "FURNACE LIONS WHIRLWIND CHARIOT FISHERMAN LOAVES MUSTARD VINEYARD FORGIVENESS MERCY PEACE "
    "RIGHTEOUSNESS WORSHIP").split()]

# Well-known verses used by Fill in the Verse, Which Book, and Verse of the Day.
FAMOUS = [
    "Genesis 1:1", "Genesis 1:27", "Exodus 14:14", "Exodus 20:3", "Numbers 6:24", "Deuteronomy 6:5",
    "Deuteronomy 31:6", "Joshua 1:9", "Ruth 1:16", "1 Samuel 16:7", "Job 19:25", "Psalm 23:1",
    "Psalm 23:4", "Psalm 27:1", "Psalm 37:4", "Psalm 46:1", "Psalm 46:10", "Psalm 118:24",
    "Psalm 119:105", "Psalm 121:1", "Psalm 139:14", "Proverbs 3:5", "Proverbs 3:6", "Proverbs 18:10",
    "Proverbs 22:6", "Ecclesiastes 3:1", "Isaiah 9:6", "Isaiah 26:3", "Isaiah 40:31", "Isaiah 41:10",
    "Isaiah 53:5", "Jeremiah 29:11", "Lamentations 3:22", "Micah 6:8", "Matthew 5:9", "Matthew 5:14",
    "Matthew 5:16", "Matthew 6:33", "Matthew 7:7", "Matthew 11:28", "Matthew 19:26", "Matthew 28:19",
    "Mark 16:15", "Luke 1:37", "Luke 2:11", "John 1:1", "John 3:16", "John 8:32", "John 10:11",
    "John 11:25", "John 14:6", "John 15:13", "Acts 1:8", "Romans 3:23", "Romans 6:23", "Romans 8:28",
    "Romans 12:2", "1 Corinthians 13:4", "1 Corinthians 13:13", "2 Corinthians 5:17", "Galatians 5:22",
    "Ephesians 2:8", "Ephesians 6:11", "Philippians 4:6", "Philippians 4:13", "Colossians 3:23",
    "1 Thessalonians 5:17", "2 Timothy 3:16", "Hebrews 11:1", "Hebrews 13:8", "James 1:5",
    "1 Peter 5:7", "1 John 1:9", "1 John 4:8", "Revelation 3:20", "Revelation 21:4",
]

# ---------------------------------------------------------------------------
# Advanced trivia packs, unlocked with diamonds earned from the daily streak.
# (key, title, cost in diamonds, questions as (question, answer, three wrong, reference))
# ---------------------------------------------------------------------------
PACKS = [
    ("kings", "Prophets and Kings", 8, [
        ("Who became the first king of the northern tribes of Israel when the kingdom split?", "Jeroboam", ["Rehoboam", "Ahab", "Omri"], "1 Kings 12:20"),
        ("Which son of Solomon was king when the kingdom split in two?", "Rehoboam", ["Jeroboam", "Abijah", "Asa"], "1 Kings 12:16-17"),
        ("Which king of Judah had fifteen years added to his life?", "Hezekiah", ["Josiah", "Uzziah", "Manasseh"], "2 Kings 20:6"),
        ("Which king began to reign at eight years old, and in his reign the book of the law was found?", "Josiah", ["Joash", "Hezekiah", "Jotham"], "2 Kings 22:1 and 22:8"),
        ("Which king of Judah was struck with leprosy for burning incense in the temple?", "Uzziah", ["Ahaz", "Amaziah", "Jehoshaphat"], "2 Chronicles 26:19"),
        ("What did Elijah cast upon Elisha when he called him?", "His mantle", ["A rope", "Oil", "A stone"], "1 Kings 19:19"),
        ("Which king of Israel was known for driving his chariot furiously?", "Jehu", ["Jehoram", "Naaman", "Joab"], "2 Kings 9:20"),
        ("Which queen killed the royal family of Judah and ruled for six years?", "Athaliah", ["Jezebel", "Maachah", "Vashti"], "2 Kings 11:1-3"),
        ("Which prophet told King Ahab he would be judged for taking Naboth's vineyard?", "Elijah", ["Elisha", "Micaiah", "Nathan"], "1 Kings 21:17-19"),
        ("Which prophet was told by God to marry Gomer?", "Hosea", ["Amos", "Joel", "Micah"], "Hosea 1:2-3"),
        ("Which prophet said he was a herdman and a gatherer of sycomore fruit?", "Amos", ["Micah", "Habakkuk", "Zephaniah"], "Amos 7:14"),
        ("Which prophet foretold that a ruler would come out of Bethlehem?", "Micah", ["Isaiah", "Malachi", "Hosea"], "Micah 5:2"),
        ("Which prophet saw the Lord high and lifted up in the year King Uzziah died?", "Isaiah", ["Jeremiah", "Ezekiel", "Daniel"], "Isaiah 6:1"),
        ("Which prophet was let down into a dungeon full of mire?", "Jeremiah", ["Isaiah", "Amos", "Elijah"], "Jeremiah 38:6"),
        ("Which Persian king let the Jews go back to build the house of the LORD in Jerusalem?", "Cyrus", ["Darius", "Ahasuerus", "Artaxerxes"], "Ezra 1:1-3"),
        ("Which is the shortest book of the Old Testament, with just one chapter?", "Obadiah", ["Haggai", "Jonah", "Nahum"], "Obadiah"),
        ("What did Elisha make a borrowed iron axe head do?", "Float on the water", ["Melt", "Turn to gold", "Disappear"], "2 Kings 6:5-6"),
        ("Which king of Israel married Jezebel?", "Ahab", ["Omri", "Jehu", "Ahaziah"], "1 Kings 16:30-31"),
    ]),
    ("jesus", "Life of Jesus, Advanced", 12, [
        ("Who was the high priest in the year Jesus was crucified?", "Caiaphas", ["Gamaliel", "Zacharias", "Eli"], "John 18:13"),
        ("What was the name of the servant whose ear Peter cut off?", "Malchus", ["Marcus", "Rhoda", "Onesimus"], "John 18:10"),
        ("What was the name of the place where Jesus prayed before he was arrested?", "Gethsemane", ["Eden", "Golgotha", "Bethany"], "Matthew 26:36"),
        ("Which devout man in the temple took the baby Jesus in his arms and blessed God?", "Simeon", ["Zacharias", "Nicodemus", "Joseph"], "Luke 2:25-28"),
        ("Which aged prophetess gave thanks when she saw the baby Jesus in the temple?", "Anna", ["Elizabeth", "Hannah", "Phoebe"], "Luke 2:36-38"),
        ("How old was Jesus when he stayed behind in the temple at Jerusalem?", "12", ["8", "13", "30"], "Luke 2:42-43"),
        ("About how old was Jesus when he began his ministry?", "About 30", ["About 20", "About 25", "About 40"], "Luke 3:23"),
        ("What name did Jesus give to James and John?", "Boanerges, the sons of thunder", ["Sons of light", "Fishers of men", "The rock"], "Mark 3:17"),
        ("Which ruler of the synagogue had a daughter whom Jesus raised?", "Jairus", ["Nicodemus", "Zacchaeus", "Simon"], "Mark 5:22-42"),
        ("In which city did Jesus raise a widow's only son?", "Nain", ["Cana", "Bethany", "Emmaus"], "Luke 7:11-15"),
        ("Toward which village were two disciples walking when the risen Jesus joined them?", "Emmaus", ["Bethany", "Nain", "Jericho"], "Luke 24:13"),
        ("According to Acts, from which mount did the disciples return after Jesus was taken up?", "The mount called Olivet", ["Mount Sinai", "Mount Carmel", "Mount Hermon"], "Acts 1:12"),
        ("How many baskets of fragments were left after Jesus fed the 5,000?", "12", ["7", "5", "3"], "Matthew 14:20"),
        ("How many baskets were left after Jesus fed the 4,000?", "7", ["12", "4", "5"], "Matthew 15:37"),
        ("At which pool with five porches did Jesus heal a man sick for 38 years?", "Bethesda", ["Siloam", "Gihon", "Hezekiah's pool"], "John 5:2-9"),
        ("In which pool did Jesus tell a man born blind to wash?", "Siloam", ["Bethesda", "Jordan", "Gihon"], "John 9:7"),
        ("What did Pilate's title on the cross say in John's Gospel?", "Jesus of Nazareth the King of the Jews", ["Jesus the Son of God", "The Lamb of God", "Jesus the Prophet of Galilee"], "John 19:19"),
        ("Which disciple is also called Levi the son of Alphaeus?", "Matthew", ["Zacchaeus", "James", "Thaddaeus"], "Mark 2:14 and Matthew 9:9"),
    ]),
    ("church", "Early Church and Letters", 16, [
        ("Who explained the book of Isaiah to an Ethiopian official in his chariot?", "Philip", ["Stephen", "Barnabas", "Silas"], "Acts 8:26-35"),
        ("What was the name of the disciple at Joppa, also called Dorcas, whom Peter raised?", "Tabitha", ["Lydia", "Rhoda", "Phoebe"], "Acts 9:36-40"),
        ("Which girl came to the door when Peter knocked after escaping from prison?", "Rhoda", ["Mary", "Lydia", "Dorcas"], "Acts 12:13"),
        ("At whose feet was Paul taught the law?", "Gamaliel", ["Caiaphas", "Nicodemus", "Annas"], "Acts 22:3"),
        ("In which city were the disciples first called Christians?", "Antioch", ["Jerusalem", "Rome", "Corinth"], "Acts 11:26"),
        ("The people of which city searched the scriptures daily and were called more noble?", "Berea", ["Thessalonica", "Athens", "Philippi"], "Acts 17:10-11"),
        ("In which city did Paul speak about an altar to the unknown god?", "Athens", ["Rome", "Ephesus", "Corinth"], "Acts 17:22-23"),
        ("Which silversmith of Ephesus stirred up a riot against Paul?", "Demetrius", ["Tychicus", "Erastus", "Aristarchus"], "Acts 19:24-29"),
        ("Which Roman governor trembled as Paul spoke of judgment to come?", "Felix", ["Festus", "Pilate", "Gallio"], "Acts 24:25"),
        ("Which book says that faith without works is dead?", "James", ["Romans", "Hebrews", "Jude"], "James 2:26"),
        ("Which book has the great chapter about heroes of faith, chapter 11?", "Hebrews", ["Romans", "James", "Galatians"], "Hebrews 11"),
        ("Which letter has the famous chapter about love, chapter 13?", "1 Corinthians", ["Romans", "1 John", "Ephesians"], "1 Corinthians 13"),
        ("Which letter describes putting on the whole armour of God?", "Ephesians", ["Galatians", "Colossians", "Philippians"], "Ephesians 6:11-17"),
        ("How many churches receive letters in Revelation chapters 2 and 3?", "7", ["12", "5", "3"], "Revelation 1:11"),
        ("Which church in Revelation was neither cold nor hot?", "Laodicea", ["Ephesus", "Sardis", "Smyrna"], "Revelation 3:14-16"),
        ("Which helper did Paul refuse to take again, causing a sharp disagreement with Barnabas?", "John Mark", ["Timothy", "Titus", "Luke"], "Acts 15:37-39"),
        ("On which island did Paul leave Titus to set things in order?", "Crete", ["Cyprus", "Malta", "Patmos"], "Titus 1:5"),
        ("Which apostle did King Herod kill with the sword in Acts 12?", "James the brother of John", ["Peter", "Stephen", "Andrew"], "Acts 12:2"),
    ]),
    ("expert", "Bible Names and Numbers, Expert", 24, [
        ("How many verses are in Psalm 119, the longest chapter of the Bible?", "176", ["150", "119", "200"], "Psalm 119"),
        ("Which verse is the shortest in the King James Version?", "Jesus wept.", ["Pray without ceasing.", "Rejoice evermore.", "Remember Lot's wife."], "John 11:35"),
        ("Which one-chapter letter comes just before Hebrews?", "Philemon", ["Jude", "3 John", "Titus"], "Philemon"),
        ("How many sons did Job have after God restored him?", "7", ["10", "3", "12"], "Job 42:13"),
        ("Who were Job's three friends who came to comfort him?", "Eliphaz, Bildad and Zophar", ["Shem, Ham and Japheth", "Hophni, Phinehas and Eli", "Hur, Caleb and Joshua"], "Job 2:11"),
        ("Who was the father of Methuselah?", "Enoch", ["Lamech", "Jared", "Seth"], "Genesis 5:21"),
        ("How many people were saved in Noah's ark?", "8", ["4", "12", "7"], "1 Peter 3:20"),
        ("Which left-handed judge killed Eglon, the king of Moab?", "Ehud", ["Othniel", "Shamgar", "Jephthah"], "Judges 3:15-21"),
        ("Which judge killed 600 Philistines with an ox goad?", "Shamgar", ["Ehud", "Samson", "Tola"], "Judges 3:31"),
        ("How many years did Solomon spend building the temple?", "7", ["13", "40", "3"], "1 Kings 6:38"),
        ("What was the name of Moses' wife?", "Zipporah", ["Miriam", "Jochebed", "Keturah"], "Exodus 2:21"),
        ("Who was Ruth's first husband?", "Mahlon", ["Chilion", "Elimelech", "Obed"], "Ruth 4:10"),
        ("How many years did David reign over Israel?", "40", ["33", "7", "50"], "1 Kings 2:11"),
        ("Which tribe received no land, because the LORD was their inheritance?", "Levi", ["Judah", "Dan", "Benjamin"], "Joshua 13:33"),
        ("What was the name of Sarah's Egyptian handmaid?", "Hagar", ["Bilhah", "Zilpah", "Keturah"], "Genesis 16:1"),
        ("How many trained servants did Abram take to rescue Lot?", "318", ["300", "120", "1,000"], "Genesis 14:14"),
        ("Which king of Salem brought out bread and wine and blessed Abram?", "Melchizedek", ["Abimelech", "Chedorlaomer", "Amraphel"], "Genesis 14:18-19"),
        ("What was the name of Samson's father?", "Manoah", ["Jephthah", "Elkanah", "Gideon"], "Judges 13:2-24"),
    ]),
]

# ---------------------------------------------------------------------------
# Devotional topics: (topic, verses, something to think about, a short prayer idea)
# ---------------------------------------------------------------------------
TOPICS = [
    ("Peace", ["John 14:27", "Philippians 4:6", "Philippians 4:7", "Isaiah 26:3"],
     "What worry can you hand over to God today instead of carrying it yourself?",
     "Ask God for his peace in the place where you feel most unsettled."),
    ("Hope", ["Romans 15:13", "Jeremiah 29:11", "Lamentations 3:22", "Lamentations 3:23"],
     "Think of one time God was faithful to you before. How does that give you hope for today?",
     "Thank God that his mercies are new every morning."),
    ("Strength", ["Isaiah 40:31", "Philippians 4:13", "Psalm 46:1", "2 Corinthians 12:9"],
     "Where do you feel weak right now? How might God's strength show up there?",
     "Tell God honestly what feels too heavy, and ask him to carry it with you."),
    ("Love", ["1 Corinthians 13:4", "1 John 4:8", "John 15:13", "Romans 8:38", "Romans 8:39"],
     "Which part of love in these verses is hardest for you? Who could you show it to today?",
     "Thank God that nothing can separate you from his love."),
    ("Forgiveness", ["1 John 1:9", "Ephesians 4:32", "Colossians 3:13", "Psalm 103:12"],
     "Is there someone you need to forgive, or something you need to bring to God?",
     "Receive God's forgiveness, and ask for help to forgive others the same way."),
    ("Comfort", ["Psalm 23:4", "Matthew 5:4", "2 Corinthians 1:3", "2 Corinthians 1:4", "Revelation 21:4"],
     "Who has comforted you in a hard time? Who might need your comfort now?",
     "Bring your sorrow to God, the God of all comfort."),
    ("Courage", ["Joshua 1:9", "Deuteronomy 31:6", "Psalm 27:1", "Isaiah 41:10"],
     "What are you afraid of today? What changes when you remember God is with you?",
     "Ask God for courage to take one brave step today."),
    ("Thankfulness", ["Psalm 100:4", "1 Thessalonians 5:18", "Psalm 107:1", "Colossians 3:17"],
     "Name three things you are thankful for right now.",
     "Spend a minute simply thanking God, without asking for anything."),
    ("Faith", ["Hebrews 11:1", "Hebrews 11:6", "Romans 10:17", "Proverbs 3:5"],
     "What is one thing you are trusting God for that you cannot see yet?",
     "Ask God to grow your faith as you hear his word."),
    ("Guidance", ["Psalm 119:105", "Proverbs 3:6", "Psalm 32:8", "James 1:5"],
     "Is there a decision in front of you? What would it look like to ask God for wisdom about it?",
     "Ask God to light the next step of your path."),
    ("Rest", ["Matthew 11:28", "Matthew 11:29", "Psalm 4:8", "Psalm 62:1"],
     "Where do you need rest: in your body, your mind, or your heart?",
     "Come to Jesus with whatever has made you weary today."),
    ("Joy", ["Nehemiah 8:10", "Psalm 16:11", "John 15:11", "Philippians 4:4"],
     "What brings you real joy? How is it different from happiness that comes and goes?",
     "Rejoice in the Lord for one good gift he has given you."),
]

VERSE_REFLECTIONS = [
    "Read the verse slowly two times. Which word or phrase stands out to you?",
    "What does this verse tell you about who God is?",
    "How could this verse change the way you live today?",
    "Is there a promise in this verse? Is there something it asks you to do?",
    "Try to remember this verse. Say it aloud three times through the day.",
    "Who could you share this verse with today?",
    "What is one word in this verse you could carry with you all day?",
    "Does this verse bring comfort, a challenge, or both? Why?",
    "Imagine hearing this verse for the very first time. What would surprise you?",
    "Turn this verse into a short prayer in your own words.",
    "What does this verse show you about how God sees you?",
    "Is there a worry this verse speaks to? Bring it to God now.",
]

# Reading plans: (key, title, number of days, list of book numbers counted from 0)
PLANS = [
    ("year", "The whole Bible in a year", 365, list(range(66))),
    ("nt90", "The New Testament in 90 days", 90, list(range(39, 66))),
    ("gospels", "The four Gospels in 30 days", 30, [39, 40, 41, 42]),
    ("wisdom", "Psalms and Proverbs in 60 days", 60, [18, 19]),
]

# ---------------------------------------------------------------------------
# Daily devotionals, one for each day of the month. Written for Time For Gold Bible App.
# (title, passage, reading, prayer)
# ---------------------------------------------------------------------------
DEVOTIONALS = [
    ("A Lamp for the Path", "Psalm 119:105",
     "A lamp in the old world did not light up a whole road. It lit the next few steps. God's word often works the "
     "same way. We may want to see the whole year ahead, but God gives enough light for today. That is not a lack "
     "of care. It is an invitation to walk with him step by step. Whether you read with your eyes, your ears, or "
     "your fingers, his word reaches you just the same, and it is enough for the next step.",
     "Lord, I do not need to see the whole road. Light my next step, and help me trust you with the rest. Amen."),
    ("New Every Morning", "Lamentations 3:22-23",
     "Jeremiah wrote these words while his city lay in ruins. Even then he could say that God's mercies are new "
     "every morning. Yesterday's mistakes do not use up today's mercy. Each morning is a fresh gift. If yesterday "
     "was hard, today is not stuck with it. God's faithfulness is not a feeling we wait for. It is a fact we can "
     "stand on, whatever kind of day we wake up to.",
     "Faithful God, thank you for mercy that is new this morning. Help me receive it, and share it with others. Amen."),
    ("The Shepherd Who Knows", "Psalm 23:1-4",
     "Sheep are not known for their eyesight or their sense of direction. They rely on the shepherd's voice. "
     "David, who had been a shepherd himself, knew how closely a good shepherd watches his flock. The Lord is that "
     "kind of shepherd. He leads, he restores, and he stays near, even in the darkest valley. You do not have to "
     "find the way alone. You only have to listen for his voice and follow.",
     "Good Shepherd, I listen for your voice today. Lead me, restore me, and stay near me. Amen."),
    ("Come and Rest", "Matthew 11:28-30",
     "Jesus did not say, come to me once you have it all together. He said, come to me, all you who are weary. "
     "Tired people are exactly who he invites. A yoke is something that joins two together to share a load. Jesus "
     "offers to walk beside us and carry the weight with us. Rest is not only sleep. It is the deep relief of "
     "knowing we are not carrying life alone.",
     "Jesus, I am tired in ways I cannot always explain. I come to you now. Give me your rest. Amen."),
    ("Be Strong and Courageous", "Joshua 1:9",
     "Joshua was taking over from Moses, a hard act to follow, and facing a land full of challenges. God did not "
     "tell him the work would be easy. He told him something better: I am with you wherever you go. Courage is not "
     "the absence of fear. It is moving forward because God goes with us. Whatever you face today, you do not "
     "face it alone.",
     "Lord, you know what I am afraid of. Give me courage for today, because you are with me. Amen."),
    ("Wonderfully Made", "Psalm 139:13-14",
     "The psalmist marveled that God shaped him before he was born. Every person, with every kind of body and "
     "ability, is made with care by the same God. Our worth does not come from what we can see, do, or earn. It "
     "comes from the One who made us and calls his work wonderful. You are not an accident or an afterthought. "
     "You are known and loved.",
     "Creator God, thank you for making me. Help me see myself, and others, the way you do. Amen."),
    ("Trust With All Your Heart", "Proverbs 3:5-6",
     "Leaning on our own understanding is natural. We want to figure things out before we take a step. But this "
     "proverb invites a deeper trust: to acknowledge God in all our ways, the big decisions and the small ones. "
     "That does not mean we stop thinking. It means we hold our plans with open hands and let God straighten the "
     "path in his time.",
     "Lord, I bring you the decisions in front of me. I trust you more than my own understanding. Amen."),
    ("Peace Beyond Understanding", "Philippians 4:6-7",
     "Paul wrote these words from prison. He knew what it was to have reasons for worry. His answer was not to "
     "pretend everything was fine, but to pray about everything, with thanksgiving. Then God's peace stands guard "
     "over our hearts and minds like a soldier at a gate. That peace does not always make sense from the outside, "
     "but it is real.",
     "God of peace, here are my worries. I give them to you with thanks. Guard my heart and mind today. Amen."),
    ("The Greatest of These", "1 Corinthians 13:4-7",
     "These verses are often read at weddings, but Paul wrote them to a church full of arguments. Love here is not "
     "a warm feeling. It is patient and kind on a hard day. It does not keep a list of wrongs. Try reading the "
     "passage and putting your own name in place of the word love. It shows us how much we need God's help, and "
     "how fully Jesus loved.",
     "Lord, make my love patient and kind. Help me love the people in front of me today. Amen."),
    ("Ask for Wisdom", "James 1:5",
     "James makes a simple promise: if anyone lacks wisdom, let him ask God, who gives generously and without "
     "scolding. God is not annoyed by our questions. He is glad when we come to him. Wisdom is not only knowing "
     "facts. It is knowing how to live well. Whatever puzzle you are facing, you can ask, and keep asking.",
     "Generous God, I need wisdom today. Thank you that you love to give it. Amen."),
    ("Mustard Seed Faith", "Matthew 17:20",
     "Jesus said faith as small as a mustard seed can move mountains. The point is not how big our faith is, but "
     "how great God is. A tiny seed planted in good soil grows. A small faith placed in a mighty God accomplishes "
     "more than we can imagine. If your faith feels small today, that is all right. Plant it anyway.",
     "Lord, my faith feels small. I place it in you, and trust you to make it grow. Amen."),
    ("Forgiven and Forgiving", "Ephesians 4:32",
     "Paul ties our forgiveness of others to God's forgiveness of us. We forgive because we have been forgiven. "
     "Forgiving does not mean saying a wrong was not wrong. It means letting go of the right to get even and "
     "trusting God with justice. It may take time. But each step of forgiveness sets our own heart a little more "
     "free.",
     "Father, thank you for forgiving me. Help me forgive the person who comes to mind right now. Amen."),
    ("The Light of the World", "Matthew 5:14-16",
     "Jesus told ordinary people, fishermen and farmers, that they were the light of the world. Light does not "
     "need to be loud. A small lamp changes a whole dark room. A kind word, a phone call, or a moment of patience "
     "can shine more than we know. Today, someone near you may need the light God has put in you.",
     "Lord, let your light shine through me today in small and simple ways. Amen."),
    ("Waiting on the Lord", "Isaiah 40:28-31",
     "Waiting is hard. We wait for answers, for healing, for change. Isaiah says those who wait on the Lord will "
     "renew their strength. Waiting on God is not empty time. It is trust in action. Like an eagle riding the "
     "wind, we are carried by a strength that is not our own. God does not grow tired, even when we do.",
     "Everlasting God, I am waiting. Renew my strength while I wait on you. Amen."),
    ("Nothing Can Separate Us", "Romans 8:38-39",
     "Paul lists everything he can think of: death, life, angels, the present, the future, height, depth. Then he "
     "adds, nor any other creature. Nothing in all creation can separate us from the love of God in Christ Jesus. "
     "Not a diagnosis, not a loss, not a mistake. When everything else feels uncertain, this stays true.",
     "Thank you, God, that nothing can separate me from your love. Let that truth hold me today. Amen."),
    ("Give Thanks in Everything", "1 Thessalonians 5:16-18",
     "Paul does not say give thanks for everything, but in everything. Not every situation is good, but God is "
     "good in every situation. Gratitude changes what we notice. Try naming three gifts from today, however small: "
     "a voice you love, a warm drink, a verse that spoke to you. Thankfulness opens our eyes to God's care.",
     "Lord, thank you for these gifts today. Teach me to give thanks in every situation. Amen."),
    ("The Good Samaritan", "Luke 10:30-37",
     "A lawyer asked Jesus, who is my neighbour? Jesus answered with a story where the hero was the person the "
     "listeners least expected. The question changed from who deserves my help to who can I help. Being a "
     "neighbour means seeing a need and stopping. Who might God be asking you to stop for today?",
     "Lord, open my eyes to the people around me who need help, and give me a willing heart. Amen."),
    ("He Restores My Soul", "Psalm 23:3",
     "Sometimes the soul wears thin. We keep going on the outside while running empty on the inside. The Shepherd "
     "restores. He leads us beside still waters, to quiet places where we can be refreshed. Taking time to be "
     "still with God is not wasted time. It is how the empty places get filled again.",
     "Shepherd of my soul, lead me to still waters today, and restore what is worn out in me. Amen."),
    ("Faith Comes by Hearing", "Romans 10:17",
     "Paul says faith comes by hearing the word of God. For many people, including those who cannot see, hearing "
     "the Bible read aloud is the main way they receive it. That is how most believers in Bible times knew the "
     "scriptures too: read aloud in a gathering. Listening to God's word is not second best. It is one of the "
     "oldest ways of all.",
     "Speak, Lord, for your servant is listening. Grow my faith as I hear your word. Amen."),
    ("Do Justly, Love Mercy", "Micah 6:8",
     "People in Micah's day wondered what kind of offering would please God. Micah's answer was simple and "
     "searching: do justly, love mercy, and walk humbly with your God. God cares about how we treat people and how "
     "we walk with him day by day. It is not complicated, but it takes a lifetime to practice.",
     "Lord, help me act fairly, love mercy, and walk humbly with you today. Amen."),
    ("All Things Work Together", "Romans 8:28",
     "This verse does not say all things are good. Some things are painful and wrong. It says God works in all "
     "things for good for those who love him. Like a weaver who uses dark threads as well as bright ones, God can "
     "bring something good out of even our hardest days. We may not see the whole pattern yet, but he does.",
     "God, I trust you to work in the hard things in my life. Help me hold on while you do. Amen."),
    ("The Way, the Truth, the Life", "John 14:1-6",
     "Thomas was honest: Lord, we do not know where you are going, so how can we know the way? Jesus did not hand "
     "him a map. He said, I am the way. Following Jesus is less about knowing every turn and more about staying "
     "close to the one who does. When the road is unclear, he is still the way.",
     "Jesus, when I do not know the way, help me stay close to you, the Way. Amen."),
    ("A Cheerful Heart", "Proverbs 17:22",
     "A merry heart does good like a medicine. Joy and laughter are gifts from God, not distractions from faith. "
     "Sharing a good laugh, singing a song, or enjoying a game with friends can lift the spirit. God made us to "
     "enjoy his good gifts. Look for a reason to smile today, and share it with someone.",
     "Lord, fill my heart with joy today, and help me bring cheer to someone else. Amen."),
    ("Strength in Weakness", "2 Corinthians 12:9-10",
     "Paul asked God three times to take away something that troubled him. God's answer was, my grace is "
     "sufficient for thee: for my strength is made perfect in weakness. Our limits are not where God's work ends. "
     "They are often where it shows most clearly. Weakness is not something to hide from God. It is a place he "
     "meets us.",
     "Lord, here are my weaknesses. Let your strength be seen in them, and let your grace be enough. Amen."),
    ("Pray Without Ceasing", "1 Thessalonians 5:17",
     "Praying without ceasing does not mean saying words every minute. It means living in an ongoing "
     "conversation with God. A quick thank you while making breakfast. A whispered help me before a hard call. A "
     "moment of praise when you hear birds outside. Prayer can be woven through an ordinary day like a thread.",
     "Lord, help me talk with you all through this day, in big moments and small ones. Amen."),
    ("A New Creation", "2 Corinthians 5:17",
     "Therefore if any man be in Christ, he is a new creature: old things are passed away; behold, all things are become new. "
     "God does not only patch up our old lives. He makes something new. Our past does not have the final word. "
     "Every day in Christ is part of a new beginning that God is still writing.",
     "Thank you, Lord, for making me new. Help me live today as the new person you are making. Amen."),
    ("Cast Your Cares", "1 Peter 5:7",
     "Peter says to cast all your care upon him, for he cares for you. To cast is to throw, to let go fully. We "
     "often hand God our worries and then take them right back. Peter gives the reason we can let go: he cares for "
     "you. God is not distant from what troubles you. He is near, and he cares.",
     "Lord, I cast my cares on you now. Help me leave them with you, because you care for me. Amen."),
    ("Be Still and Know", "Psalm 46:10",
     "In a noisy world, God says, be still, and know that I am God. Stillness is not easy. Our minds race and our "
     "devices buzz. But in quiet moments we remember who God is: our refuge and strength, a very present help. "
     "Take one quiet minute today. Breathe slowly, and remember that God is God.",
     "God, quiet my heart. In this moment of stillness, help me know that you are God. Amen."),
    ("The Word Became Flesh", "John 1:1-14",
     "John begins his Gospel at the very beginning: in the beginning was the Word. Then he says something amazing: "
     "the Word was made flesh, and dwelt among us. God did not stay far away. In Jesus, he came close, lived among "
     "people, ate with them, touched them, and healed them. God knows our lives from the inside.",
     "Jesus, thank you for coming close. Help me know you are with me in every part of my life. Amen."),
    ("Running the Race", "Hebrews 12:1-2",
     "The writer of Hebrews pictures a great crowd of faithful people who have gone before us, cheering us on. "
     "We run our race with patience, looking unto Jesus. The Christian life is more like a long-distance race "
     "than a sprint. Keep going at your own pace. Keep your attention on Jesus, who finished the race before us.",
     "Lord Jesus, help me keep going today with patience, with my heart fixed on you. Amen."),
    ("All Things New", "Revelation 21:3-5",
     "The Bible ends with a promise: God will wipe away every tear, and there will be no more death, sorrow, crying "
     "or pain. He who sat upon the throne said, Behold, I make all things new. Every hardship we carry now has an "
     "end. This hope does not erase today's pain, but it gives it a horizon. God's story ends in joy.",
     "Lord, thank you for the hope of a world made new. Help me live with that hope today. Amen."),
]

# Short sayings for the Daily Biblical Quote (the words come from the chosen translation).
QUOTES = [
    "Proverbs 15:1", "Proverbs 16:3", "Proverbs 16:9", "Proverbs 17:17", "Proverbs 27:17", "Proverbs 4:23",
    "Proverbs 12:25", "Proverbs 16:24", "Proverbs 18:24", "Proverbs 19:21", "Proverbs 31:25", "Ecclesiastes 4:9",
    "Ecclesiastes 3:11", "Psalm 34:8", "Psalm 37:5", "Psalm 55:22", "Psalm 56:3", "Psalm 90:12", "Psalm 103:2",
    "Psalm 145:18", "Psalm 147:3", "Psalm 150:6", "Isaiah 40:8", "Isaiah 43:2", "Zephaniah 3:17", "Nahum 1:7",
    "Matthew 5:8", "Matthew 6:34", "Matthew 7:12", "Matthew 22:39", "Mark 9:23", "Luke 6:31", "Luke 6:38",
    "John 8:12", "John 13:34", "John 16:33", "Acts 20:35", "Romans 12:12", "Romans 12:21", "Romans 15:7",
    "1 Corinthians 10:31", "1 Corinthians 16:14", "Galatians 6:2", "Galatians 6:9", "Ephesians 4:2",
    "Philippians 4:4", "Colossians 3:2", "Colossians 4:6", "1 Thessalonians 5:11", "2 Timothy 1:7",
    "Hebrews 10:24", "Hebrews 13:2", "James 1:19", "James 4:8", "1 Peter 4:8", "1 John 3:18", "1 John 4:19",
    "Psalm 19:14", "Psalm 30:5", "Proverbs 11:25",
]

# ---------------------------------------------------------------------------
# Kids Corner: Bible stories retold simply, and lessons about God.
# (title, passage to read, story, what it teaches, question to talk about, memory verse)
# ---------------------------------------------------------------------------
KIDS_STORIES = [
    ("God Makes Everything", "Genesis 1:1",
     "In the very beginning, there was nothing at all. Then God spoke, and light appeared! Over six days God made "
     "the sky, the seas, the land, trees and flowers, the sun, moon and stars, fish and birds, and every kind of "
     "animal. Last of all God made people, a man and a woman, and he made them to be like him and to be his friends. "
     "God looked at everything he made and said it was very good. On the seventh day, God rested.",
     "God made everything, and he made you on purpose.", "What is your favorite thing that God made?",
     "Genesis 1:1"),
    ("Noah and the Big Boat", "Genesis 6:14",
     "The world had become full of people doing wrong, but Noah loved God. God told Noah to build a huge boat called "
     "an ark. Noah obeyed, even though it took a very long time. Then animals came, two by two, and Noah's family "
     "went inside. It rained for forty days and forty nights! The ark floated safely on the water. When the flood "
     "was over, God put a rainbow in the sky as a promise never to flood the whole earth again.",
     "God keeps his promises, and it is good to obey him.", "What does a rainbow remind you of now?",
     "Genesis 9:13"),
    ("Abraham Counts the Stars", "Genesis 15:5",
     "Abraham and his wife Sarah were very old and had no children. One night God took Abraham outside and said, "
     "look up at the stars. Can you count them? God promised that Abraham's family would be more than all those "
     "stars. Abraham believed God. Many years later, when they were very old, Sarah had a baby boy named Isaac, and "
     "they laughed with joy.",
     "Nothing is too hard for God, and he always keeps his word.", "What is something you are waiting for?",
     "Genesis 18:14"),
    ("Joseph Forgives His Brothers", "Genesis 37:3",
     "Joseph's father gave him a beautiful coat of many colors. His brothers were jealous and sold him to traders "
     "who took him to Egypt. Joseph had many hard years, but God was with him. In time Joseph became a great leader "
     "in Egypt and saved many people from hunger. When his brothers came asking for food, Joseph forgave them and "
     "hugged them. He said that God had turned the bad into good.",
     "God can turn bad things into good, and we can forgive.", "Is there someone you can forgive today?",
     "Genesis 50:20"),
    ("Moses and the Red Sea", "Exodus 14:21",
     "God's people were slaves in Egypt, and God chose Moses to lead them out. When they reached the Red Sea, the "
     "king's army was chasing them. The people were scared! Moses held out his hand, and God sent a strong wind that "
     "split the sea in two. The people walked across on dry ground, with walls of water on each side. God saved "
     "his people.",
     "God is powerful and he takes care of his people.", "When do you feel scared? Who can you ask for help?",
     "Exodus 14:14"),
    ("David and the Giant", "1 Samuel 17:45",
     "A giant named Goliath shouted at God's people every day, and everyone was afraid of him. But a young shepherd "
     "boy named David was not afraid. He said, God helped me fight a lion and a bear, and he will help me now. David "
     "took his sling and five smooth stones. With one stone, the giant fell down! David knew the battle belonged to "
     "the Lord.",
     "With God's help, even small people can do big things.", "What feels like a giant problem to you?",
     "1 Samuel 17:47"),
    ("Daniel in the Lions' Den", "Daniel 6:10",
     "Daniel loved God and prayed to him three times every day. Some jealous men tricked the king into making a law "
     "that no one could pray to God. Daniel kept praying anyway. So he was thrown into a den of hungry lions! But "
     "God sent an angel to shut the lions' mouths. In the morning, Daniel was safe, and the king praised Daniel's "
     "God.",
     "We can always talk to God, and he is with us.", "When can you pray to God each day?",
     "Daniel 6:22"),
    ("Jonah and the Big Fish", "Jonah 1:17",
     "God told Jonah to go to the city of Nineveh and tell the people to stop doing wrong. Jonah ran the other way "
     "and got on a ship. A big storm came, and Jonah ended up in the sea, where a great fish swallowed him! Inside "
     "the fish, Jonah prayed. After three days the fish spat him onto dry land. This time Jonah obeyed, and the "
     "people of Nineveh turned back to God.",
     "God gives second chances, and he loves all people.", "Why do you think God gave Jonah a second chance?",
     "Jonah 2:9"),
    ("Baby Jesus Is Born", "Luke 2:7",
     "Mary and Joseph traveled to the little town of Bethlehem. There was no room for them in the inn, so when baby "
     "Jesus was born, Mary laid him in a manger, where animals eat. That night angels appeared to shepherds in the "
     "fields and said, do not be afraid, we bring you good news of great joy! The shepherds hurried to see the baby. "
     "God's Son had come to earth.",
     "God loves us so much that he sent Jesus.", "Why is Jesus' birthday such good news?",
     "Luke 2:11"),
    ("Jesus Calms the Storm", "Mark 4:39",
     "Jesus and his friends were in a boat on a lake when a terrible storm came. Waves splashed into the boat, and "
     "the disciples were very afraid. Jesus was asleep! They woke him up and cried, don't you care? Jesus stood up "
     "and said to the wind and waves, peace, be still. Everything became calm. His friends said, even the wind and "
     "the sea obey him!",
     "Jesus is stronger than anything that scares us.", "What can you do when you feel afraid?",
     "Psalm 56:3"),
    ("A Boy Shares His Lunch", "John 6:9",
     "A huge crowd of more than five thousand people had followed Jesus, and they were hungry. A boy had five small "
     "loaves of bread and two fish, and he gave them to Jesus. Jesus thanked God and shared the food out. Everyone "
     "ate until they were full, and there were twelve baskets of leftovers!",
     "When we give what we have to Jesus, he can do amazing things with it.", "What is something you could share?",
     "Luke 6:38"),
    ("The Kind Samaritan", "Luke 10:33",
     "Jesus told a story about a man who was hurt by robbers and left by the road. A priest walked by and did not "
     "help. Another man walked by and did not help. Then a man from Samaria came along. People from Samaria and the "
     "hurt man's people did not usually get along, but he stopped, bandaged the man, and took care of him.",
     "God wants us to be kind to everyone, even people who are different from us.", "How can you be a good neighbor?",
     "Luke 10:27"),
    ("Zacchaeus Climbs a Tree", "Luke 19:4",
     "Zacchaeus was a tax collector who had taken too much money from people. He was also very short. When Jesus "
     "came to town, Zacchaeus climbed a sycamore tree to see him. Jesus stopped, looked up, and said, Zacchaeus, "
     "come down! I am coming to your house today. Zacchaeus was so happy that he gave half his things to the poor "
     "and paid back everyone he had cheated.",
     "Jesus loves people and can change their hearts.", "How did meeting Jesus change Zacchaeus?",
     "Luke 19:10"),
    ("The Lost Sheep", "Luke 15:4",
     "Jesus told a story about a shepherd who had one hundred sheep. One little sheep wandered away and got lost. "
     "The shepherd left the other ninety-nine and searched until he found it. Then he carried it home on his "
     "shoulders and threw a party with his friends!",
     "God loves each person, and he never stops looking for us.", "How does it feel to know God cares about you?",
     "Luke 15:7"),
    ("Jesus Is Alive!", "Luke 24:6",
     "Jesus died on a cross, and his friends were very sad. They put his body in a tomb and rolled a big stone in "
     "front of it. But on the third day, some women went to the tomb, and the stone was rolled away! An angel said, "
     "he is not here, he is risen! Jesus was alive again, and he showed himself to his friends. That is why we "
     "celebrate Easter.",
     "Jesus beat death, and he gives us new life.", "Who can you tell the good news that Jesus is alive?",
     "John 11:25"),
]

# Lessons about God for kids: (title, short lesson, verse)
KIDS_LESSONS = [
    ("What is the Bible?", "The Bible is God's book. It has 66 smaller books inside it, written over many years by "
     "many people, and God guided all of it. The Old Testament tells about God's people before Jesus. The New "
     "Testament tells about Jesus and his friends. The Bible helps us know God and how to live.", "2 Timothy 3:16"),
    ("God made you", "God made everything, and he made you too. He knows your name and everything about you, and he "
     "thinks you are wonderful.", "Psalm 139:14"),
    ("God loves you", "God loves you more than anyone ever could. He loved us so much that he sent his Son Jesus.",
     "John 3:16"),
    ("God is always with you", "You are never alone. God is with you at home, at school, at night, and everywhere "
     "you go.", "Joshua 1:9"),
    ("God hears your prayers", "Prayer is talking to God. You can talk to him any time about anything, out loud or "
     "in your heart, and he listens.", "Psalm 145:18"),
    ("God forgives", "Everybody does wrong things sometimes. When we tell God we are sorry, he forgives us and "
     "helps us do better.", "1 John 1:9"),
    ("God is good", "Everything good comes from God: family, friends, food, music, and fun. We can thank him for "
     "all of it.", "Psalm 34:8"),
    ("God helps you be brave", "When you feel scared, you can remember that God is bigger than anything. You can "
     "ask him to help you be brave.", "Psalm 56:3"),
    ("Jesus is God's Son", "Jesus came to earth as a baby, grew up, healed people, taught about God, died on the "
     "cross for our sins, and rose again. He wants to be your friend forever.", "John 14:6"),
    ("Love one another", "Jesus said the most important things are to love God and to love other people. Being "
     "kind, sharing and helping are ways to show love.", "John 13:34"),
]

# Easy questions for the Kids Quiz: (question, answer, three wrong, reference)
KIDS_QUIZ = [
    ("Who made the whole world?", "God", ["Noah", "Moses", "A king"], "Genesis 1:1"),
    ("Who built a big boat called an ark?", "Noah", ["David", "Jonah", "Peter"], "Genesis 6:14"),
    ("What did God put in the sky as a promise after the flood?", "A rainbow", ["A star", "A cloud", "The moon"], "Genesis 9:13"),
    ("What did David use to beat the giant Goliath?", "A sling and a stone", ["A sword", "A bow and arrow", "A big stick"], "1 Samuel 17:49"),
    ("What animals were in the den with Daniel?", "Lions", ["Bears", "Wolves", "Tigers"], "Daniel 6:16"),
    ("What swallowed Jonah?", "A great fish", ["A lion", "A bird", "A camel"], "Jonah 1:17"),
    ("Where was baby Jesus laid after he was born?", "In a manger", ["In a boat", "In a palace", "In a tent"], "Luke 2:7"),
    ("Who told the shepherds that Jesus was born?", "Angels", ["Kings", "Fishermen", "Soldiers"], "Luke 2:8-11"),
    ("What did Jesus say to the storm?", "Peace, be still", ["Go away", "Rain harder", "Stop right now"], "Mark 4:39"),
    ("How many loaves of bread did the boy give Jesus?", "5", ["2", "10", "12"], "John 6:9"),
    ("What did Zacchaeus climb to see Jesus?", "A tree", ["A wall", "A mountain", "A ladder"], "Luke 19:4"),
    ("How many sheep did the shepherd have before one got lost?", "100", ["10", "12", "50"], "Luke 15:4"),
    ("What was special about Joseph's coat?", "It had many colors", ["It was made of gold", "It could fly", "It was very long"], "Genesis 37:3"),
    ("What did God split in two so his people could cross?", "The Red Sea", ["A mountain", "A big tree", "A river of fire"], "Exodus 14:21"),
    ("On which day did Jesus come alive again?", "The third day", ["The first day", "The tenth day", "The seventh day"], "Luke 24:7"),
    ("What is talking to God called?", "Prayer", ["Singing", "Reading", "Sleeping"], "Psalm 145:18"),
    ("How many books are in the Bible?", "66", ["10", "12", "100"], "Genesis to Revelation"),
    ("Who was the mother of Jesus?", "Mary", ["Sarah", "Ruth", "Esther"], "Luke 2:7"),
]

# "What did you learn?" questions for each kids story and lesson: title -> [(question, answer, three wrong)]
KIDS_CHECK = {
    "God Makes Everything": [
        ("How did God make the world?", "He spoke, and it happened", ["He used a big machine", "Angels built it", "It made itself"]),
        ("What did God make last of all?", "People", ["Fish", "Stars", "Trees"]),
        ("What did God do on the seventh day?", "He rested", ["He made the sun", "He made the animals", "He built a city"]),
    ],
    "Noah and the Big Boat": [
        ("What did God ask Noah to build?", "An ark, a huge boat", ["A tall tower", "A house", "A bridge"]),
        ("How long did it rain?", "Forty days and forty nights", ["One day", "Seven days", "One year"]),
        ("What does the rainbow remind us of?", "God keeps his promises", ["It is going to rain", "Summer is coming", "Noah was tired"]),
    ],
    "Abraham Counts the Stars": [
        ("What did God ask Abraham to look at?", "The stars", ["The sea", "The sand", "The trees"]),
        ("What was the name of Abraham and Sarah's baby?", "Isaac", ["Jacob", "Joseph", "David"]),
        ("What does this story teach?", "Nothing is too hard for God", ["Stars are far away", "Old people cannot have fun", "We should count things"]),
    ],
    "Joseph Forgives His Brothers": [
        ("What did Joseph's father give him?", "A coat of many colors", ["A gold ring", "A horse", "A sword"]),
        ("Where was Joseph taken?", "Egypt", ["Rome", "Bethlehem", "Nineveh"]),
        ("What did Joseph do when his brothers came for food?", "He forgave them", ["He sent them away", "He put them in jail", "He hid from them"]),
    ],
    "Moses and the Red Sea": [
        ("Who did God choose to lead his people out of Egypt?", "Moses", ["Noah", "David", "Jonah"]),
        ("What happened to the Red Sea?", "God split it in two", ["It dried up slowly", "It froze", "It turned red"]),
        ("How did the people cross the sea?", "On dry ground", ["In boats", "By swimming", "On a bridge"]),
    ],
    "David and the Giant": [
        ("What was the giant's name?", "Goliath", ["Samson", "Pharaoh", "Herod"]),
        ("What was David's job?", "A shepherd", ["A soldier", "A fisherman", "A king's cook"]),
        ("Who helped David win?", "God", ["The army", "His brothers", "A lion"]),
    ],
    "Daniel in the Lions' Den": [
        ("How many times a day did Daniel pray?", "Three times", ["Once", "Ten times", "Never"]),
        ("Why was Daniel put in the lions' den?", "He kept praying to God", ["He stole something", "He was rude to the king", "He was lost"]),
        ("Who shut the lions' mouths?", "An angel God sent", ["The king", "Daniel", "A zookeeper"]),
    ],
    "Jonah and the Big Fish": [
        ("Where did God tell Jonah to go?", "Nineveh", ["Egypt", "Bethlehem", "Rome"]),
        ("What did Jonah do inside the fish?", "He prayed", ["He slept the whole time", "He sang a funny song", "He went fishing"]),
        ("What does Jonah's story teach?", "God gives second chances", ["Fish are scary", "Boats are dangerous", "We should run away"]),
    ],
    "Baby Jesus Is Born": [
        ("In which town was Jesus born?", "Bethlehem", ["Nazareth", "Jerusalem", "Nineveh"]),
        ("Where did Mary lay baby Jesus?", "In a manger", ["In a crib of gold", "In a boat", "In a basket by the river"]),
        ("Who did the angels tell about Jesus first?", "Shepherds", ["Kings", "Soldiers", "Fishermen"]),
    ],
    "Jesus Calms the Storm": [
        ("Where were Jesus and his friends?", "In a boat on a lake", ["On a mountain", "In a house", "In the desert"]),
        ("What was Jesus doing when the storm started?", "Sleeping", ["Fishing", "Eating", "Singing"]),
        ("What happened when Jesus said, peace, be still?", "The storm became calm", ["It rained harder", "The boat sank", "Nothing happened"]),
    ],
    "A Boy Shares His Lunch": [
        ("What food did the boy share?", "Five loaves and two fish", ["Ten apples", "A big cake", "Three bowls of soup"]),
        ("About how many people were fed?", "More than five thousand", ["Twelve", "One hundred", "Fifty"]),
        ("How many baskets of leftovers were there?", "Twelve", ["None", "Two", "One hundred"]),
    ],
    "The Kind Samaritan": [
        ("What happened to the man on the road?", "Robbers hurt him", ["He got lost", "He fell asleep", "He lost his dog"]),
        ("Who stopped to help him?", "A man from Samaria", ["A priest", "A king", "Nobody"]),
        ("What does this story teach?", "Be kind to everyone", ["Stay home", "Only help friends", "Roads are dangerous"]),
    ],
    "Zacchaeus Climbs a Tree": [
        ("Why did Zacchaeus climb a tree?", "He was short and wanted to see Jesus", ["To pick fruit", "To hide from Jesus", "To find his cat"]),
        ("Where did Jesus say he would go?", "To Zacchaeus' house", ["To the temple", "Back home", "To the sea"]),
        ("What did Zacchaeus do after meeting Jesus?", "He gave to the poor and paid people back", ["He climbed another tree", "He ran away", "He took more money"]),
    ],
    "The Lost Sheep": [
        ("How many sheep did the shepherd have?", "One hundred", ["Ten", "Twelve", "One thousand"]),
        ("What did the shepherd do when one was lost?", "He searched until he found it", ["He forgot about it", "He bought a new one", "He went to sleep"]),
        ("What does this story teach?", "God loves each one of us", ["Sheep are silly", "Shepherds are tired", "Counting is hard"]),
    ],
    "Jesus Is Alive!": [
        ("What was in front of Jesus' tomb?", "A big stone", ["A gate", "A tree", "A river"]),
        ("What did the angel say?", "He is not here, he is risen", ["He is sleeping", "Come back tomorrow", "Go away"]),
        ("What holiday celebrates Jesus coming alive again?", "Easter", ["Christmas", "Thanksgiving", "A birthday"]),
    ],
    "What is the Bible?": [
        ("How many books are in the Bible?", "66", ["1", "12", "100"]),
        ("Which part of the Bible tells about Jesus and his friends?", "The New Testament", ["The Old Testament", "The dictionary", "The index"]),
    ],
    "God made you": [
        ("Who made you?", "God", ["Nobody", "A robot", "The sun"]),
        ("What does God think about you?", "You are wonderful", ["You are boring", "You are too small", "He does not know you"]),
    ],
    "God loves you": [
        ("How much does God love you?", "More than anyone ever could", ["A little bit", "Only on good days", "Not at all"]),
        ("Who did God send because he loves us?", "His Son Jesus", ["A king", "A prophet only", "A rainbow"]),
    ],
    "God is always with you": [
        ("When is God with you?", "Everywhere and all the time", ["Only at church", "Only in the daytime", "Only when you are good"]),
        ("Are you ever really alone?", "No, God is with you", ["Yes, always", "Only at night", "Only at school"]),
    ],
    "God hears your prayers": [
        ("What is prayer?", "Talking to God", ["Eating dinner", "Playing a game", "Reading a map"]),
        ("When can you pray?", "Any time", ["Only on Sunday", "Only at bedtime", "Only out loud"]),
    ],
    "God forgives": [
        ("What happens when we tell God we are sorry?", "He forgives us", ["He stays angry", "He forgets us", "Nothing happens"]),
        ("Does everybody do wrong things sometimes?", "Yes, everybody does", ["No, nobody does", "Only grown ups", "Only kids"]),
    ],
    "God is good": [
        ("Where does every good thing come from?", "God", ["The store", "Luck", "Nowhere"]),
        ("What can we do for all the good things we have?", "Thank God", ["Hide them", "Complain", "Forget them"]),
    ],
    "God helps you be brave": [
        ("What can you do when you feel scared?", "Ask God to help you be brave", ["Pretend nothing is wrong", "Run away forever", "Never tell anyone"]),
        ("Is anything bigger than God?", "No, God is bigger than anything", ["Yes, storms", "Yes, giants", "Yes, the dark"]),
    ],
    "Jesus is God's Son": [
        ("What did Jesus do after he died on the cross?", "He rose again", ["He stayed in the tomb", "He became a king of Rome", "He went to sea"]),
        ("What does Jesus want to be?", "Your friend forever", ["A stranger", "A teacher only for grown ups", "Far away"]),
    ],
    "Love one another": [
        ("What did Jesus say is most important?", "Love God and love other people", ["Win every game", "Be the strongest", "Have the most toys"]),
        ("Which of these is a way to show love?", "Sharing and helping", ["Shouting", "Grabbing toys", "Teasing"]),
    ],
}

# ---------------------------------------------------------------------------
# My House: rooms and things to buy with diamonds. (key, name, cost, picture, description)
# The living room is free. Other rooms must be unlocked before buying their items.
# ---------------------------------------------------------------------------
HOUSE_ROOMS = [
    ("living", "Living room", 0, "🛋️", "A cozy room to rest and read together."),
    ("kitchen", "Kitchen", 8, "🍳", "A warm kitchen for sharing meals."),
    ("bedroom", "Bedroom", 8, "🛏️", "A quiet room for sleep and bedtime prayers."),
    ("garden", "Garden", 12, "🌳", "A green garden full of life."),
    ("music", "Music room", 16, "🎵", "A room for singing praises."),
]
HOUSE_ITEMS = {
    "living": [
        ("sofa", "Comfy sofa", 4, "🛋️", "a soft blue sofa with big cushions"),
        ("rug", "Woven rug", 2, "🧶", "a warm woven rug"),
        ("bookshelf", "Bookshelf", 4, "📚", "a tall bookshelf full of books"),
        ("lamp", "Reading lamp", 3, "💡", "a bright reading lamp"),
        ("biblestand", "Family Bible stand", 5, "📖", "a wooden stand holding a big family Bible"),
        ("fireplace", "Fireplace", 8, "🔥", "a crackling fireplace"),
        ("clock", "Chiming clock", 3, "🕰️", "a clock that chimes on the hour"),
    ],
    "kitchen": [
        ("table", "Kitchen table", 4, "🍽️", "a big table with room for everyone"),
        ("oven", "Bread oven", 6, "🍞", "an oven that smells of fresh bread"),
        ("fruit", "Fruit bowl", 2, "🍎", "a bowl of apples, grapes and figs"),
        ("kettle", "Tea kettle", 2, "🫖", "a whistling tea kettle"),
        ("honey", "Honey jar", 2, "🍯", "a jar of golden honey"),
    ],
    "bedroom": [
        ("bed", "Snug bed", 5, "🛏️", "a snug bed"),
        ("quilt", "Patchwork quilt", 3, "🧵", "a colorful patchwork quilt"),
        ("nightlight", "Star night light", 2, "⭐", "a night light that glows like stars"),
        ("toychest", "Toy chest", 4, "🧸", "a toy chest with a teddy bear"),
        ("window", "Window seat", 4, "🪟", "a window seat with soft pillows"),
    ],
    "garden": [
        ("figtree", "Fig tree", 6, "🌳", "a shady fig tree"),
        ("veggies", "Vegetable patch", 4, "🥕", "a vegetable patch with carrots and beans"),
        ("bench", "Garden bench", 3, "🪑", "a wooden bench to sit and pray"),
        ("birdhouse", "Birdhouse", 3, "🐦", "a birdhouse with singing birds"),
        ("fountain", "Fountain", 8, "⛲", "a splashing fountain"),
        ("sheep", "Little lamb", 10, "🐑", "a friendly little lamb"),
    ],
    "music": [
        ("piano", "Piano", 10, "🎹", "a shiny piano"),
        ("harp", "Harp", 8, "🎶", "a harp like King David played"),
        ("guitar", "Guitar", 6, "🎸", "a guitar for worship songs"),
        ("drum", "Drum", 4, "🥁", "a drum for keeping the beat"),
        ("hymnal", "Song books", 2, "📘", "a stack of song books"),
    ],
}

# Avatar choices: (setting key, label, options as (value, words a screen reader says))
AVATAR_OPTIONS = [
    ("skin", "Skin tone", [("#f6d7c3", "light"), ("#e8b896", "light tan"), ("#c68e68", "medium"),
                           ("#a0694a", "medium brown"), ("#7a4a2e", "brown"), ("#4f3020", "deep brown")]),
    ("hair", "Hair style", [("short", "short hair"), ("long", "long hair"), ("curly", "curly hair"),
                            ("braids", "braids"), ("ponytail", "a ponytail"), ("bald", "no hair")]),
    ("haircolor", "Hair color", [("#1d1a17", "black"), ("#5a3a22", "brown"), ("#c99a4a", "blond"),
                                 ("#a3471f", "red"), ("#9a9a9a", "gray"), ("#f2f2f2", "white")]),
    ("shirt", "Shirt color", [("#3a6fd8", "blue"), ("#d83a3a", "red"), ("#3aa857", "green"),
                              ("#8a4fd8", "purple"), ("#f2b233", "yellow"), ("#f27bb0", "pink")]),
    ("extra", "Extra", [("none", "nothing extra"), ("glasses", "glasses"), ("sunglasses", "sunglasses"),
                        ("hat", "a hat"), ("bow", "a hair bow"), ("headphones", "headphones"), ("crown", "a crown")]),
    ("friend", "Companion", [("none", "no companion"), ("guidedog", "a guide dog"), ("cat", "a cat"),
                             ("lamb", "a lamb"), ("dove", "a dove")]),
]

# ---------------------------------------------------------------------------
# Music: classic hymns (background written for Time For Gold Bible App; songs open on YouTube),
# gospel music styles, and gospel music in other languages.
# (title, writer, year, Bible passage, background)
# ---------------------------------------------------------------------------
HYMNS = [
    ("Amazing Grace", "John Newton", "1779", "Ephesians 2:8",
     "John Newton was once the captain of a slave ship. After he turned to God he became a minister in Olney, "
     "England, and spoke out against the slave trade. This hymn tells his own story of being lost and found."),
    ("Blessed Assurance", "Fanny Crosby", "1873", "Hebrews 10:22",
     "Fanny Crosby was blind from when she was a baby, and she wrote thousands of hymns. Her friend Phoebe Knapp "
     "played her a new tune, and Fanny wrote these words to go with it."),
    ("It Is Well with My Soul", "Horatio Spafford", "1873", "Philippians 4:7",
     "Horatio Spafford wrote this after his four daughters died when their ship sank crossing the Atlantic. "
     "Even in great sorrow, he wrote of the peace God gives. Philip Bliss wrote the tune."),
    ("Holy, Holy, Holy", "Reginald Heber", "1826", "Revelation 4:8",
     "Reginald Heber, an English minister, wrote this hymn of praise to the Trinity. It echoes the song of "
     "heaven in Revelation chapter 4."),
    ("Praise God, from Whom All Blessings Flow (the Doxology)", "Thomas Ken", "1674", "Psalm 150:6",
     "Thomas Ken wrote these lines to end the morning and evening hymns he made for students at Winchester "
     "College in England. Churches around the world still sing them."),
    ("Rock of Ages", "Augustus Toplady", "1776", "1 Corinthians 10:4",
     "Augustus Toplady was an English minister. The hymn pictures Christ as a rock with a safe place to hide, "
     "like Moses in the cleft of the rock."),
    ("What a Friend We Have in Jesus", "Joseph Scriven", "1855", "Philippians 4:6",
     "Joseph Scriven moved from Ireland to Canada and wrote this as a poem to comfort his mother. It reminds us "
     "to carry everything to God in prayer."),
    ("Jesus Loves Me", "Anna Bartlett Warner", "1860", "Luke 18:16",
     "Anna Warner wrote these words as part of a novel. William Bradbury added a tune, and it became one of the "
     "best loved children's hymns in the world."),
    ("A Mighty Fortress Is Our God", "Martin Luther", "about 1529", "Psalm 46:1",
     "Martin Luther, the German reformer, based this hymn on Psalm 46. Frederick Hedge's English words from 1853 "
     "are the ones many people sing."),
    ("Come, Thou Fount of Every Blessing", "Robert Robinson", "1758", "1 Samuel 7:12",
     "Robert Robinson wrote this when he was only 22. It speaks of raising an Ebenezer, a stone of help, as "
     "Samuel did."),
    ("Joyful, Joyful, We Adore Thee", "Henry van Dyke", "1907", "Psalm 100:1",
     "Henry van Dyke wrote these words to fit the famous Ode to Joy melody from Beethoven's Ninth Symphony."),
    ("Be Thou My Vision", "Ancient Irish poem", "English 1905 and 1912", "Psalm 16:8",
     "This comes from a very old Irish prayer. Mary Byrne translated it in 1905 and Eleanor Hull made it into "
     "verse in 1912. It is sung to an Irish folk tune called Slane."),
    ("Nearer, My God, to Thee", "Sarah Flower Adams", "1841", "Genesis 28:12",
     "Sarah Flower Adams based this hymn on Jacob's dream of a stairway reaching to heaven."),
    ("Abide with Me", "Henry Francis Lyte", "1847", "Luke 24:29",
     "Henry Lyte wrote this near the end of his life, when he was very ill. The words come from the two "
     "disciples asking Jesus to stay with them at evening."),
    ("Just As I Am", "Charlotte Elliott", "1835", "John 6:37",
     "Charlotte Elliott was often ill and felt she could do little for God. She wrote this hymn about coming to "
     "Jesus exactly as we are."),
    ("Crown Him with Many Crowns", "Matthew Bridges", "1851", "Revelation 19:12",
     "Matthew Bridges wrote this hymn of praise from Revelation, where Christ wears many crowns."),
    ("All Hail the Power of Jesus' Name", "Edward Perronet", "1779", "Philippians 2:9",
     "Edward Perronet worked with John and Charles Wesley. This hymn calls all creation to crown Jesus Lord of all."),
    ("O for a Thousand Tongues to Sing", "Charles Wesley", "1739", "Psalm 35:28",
     "Charles Wesley wrote over six thousand hymns. He wrote this one to celebrate the first anniversary of his "
     "own coming to faith."),
    ("Fairest Lord Jesus", "German hymn", "1677, English 1850", "Psalm 45:2",
     "This hymn first appeared in a German hymn book in 1677. It praises Jesus as more beautiful than all of "
     "nature."),
    ("Softly and Tenderly Jesus Is Calling", "Will L. Thompson", "1880", "Matthew 11:28",
     "Will Thompson, a songwriter from Ohio, wrote this gentle invitation to come home to Jesus."),
    ("I Need Thee Every Hour", "Annie S. Hawks", "1872", "John 15:5",
     "Annie Hawks was a homemaker in Brooklyn. She wrote these words during an ordinary busy morning, and her "
     "pastor Robert Lowry wrote the tune."),
    ("Joy to the World", "Isaac Watts", "1719", "Psalm 98:4",
     "Isaac Watts, called the father of English hymns, based this on Psalm 98. Today it is sung at Christmas."),
    ("Silent Night", "Joseph Mohr, music by Franz Gruber", "1818", "Luke 2:7",
     "This carol was first sung on Christmas Eve 1818 in a small church in Austria, played on a guitar."),
    ("Swing Low, Sweet Chariot", "African American spiritual", "1800s", "2 Kings 2:11",
     "This spiritual was sung by enslaved people in America. It remembers Elijah being carried to heaven, and "
     "it carried a hope of freedom."),
    ("Were You There", "African American spiritual", "1800s", "John 19:17",
     "This spiritual asks the listener to stand at the cross and the tomb, and to feel what happened there."),
    ("Go Tell It on the Mountain", "African American spiritual", "1800s", "Luke 2:17",
     "A joyful Christmas spiritual about spreading the news that Jesus is born."),
]

# Gospel music styles: (name, description, YouTube search words)
MUSIC_STYLES = [
    ("Traditional gospel", "Soulful church music with big voices and organ.", "traditional black gospel music"),
    ("Gospel choirs", "Mass choirs singing praise.", "gospel choir"),
    ("Southern gospel", "Quartets and close harmony from the American South.", "southern gospel music"),
    ("Spirituals", "Songs of faith and hope from African American history.", "african american spirituals"),
    ("Classic hymns", "Church hymns sung by choirs and congregations.", "classic hymns"),
    ("Instrumental hymns", "Hymn tunes on piano, organ or guitar, with no words.", "instrumental hymns piano"),
    ("A cappella hymns", "Hymns sung by voices alone.", "a cappella hymns"),
    ("Praise and worship", "Modern worship songs for church and home.", "praise and worship songs"),
    ("Contemporary Christian", "Christian pop and rock.", "contemporary christian music"),
    ("Bluegrass gospel", "Banjos, fiddles and mountain harmony.", "bluegrass gospel"),
    ("Country gospel", "Gospel songs with a country sound.", "country gospel"),
    ("Christian hip hop", "Faith-filled rap and hip hop.", "christian hip hop"),
    ("Reggae gospel", "Gospel with a Caribbean beat.", "reggae gospel"),
    ("African gospel", "Joyful gospel from across Africa.", "african gospel music"),
    ("Kids worship songs", "Fun songs about God for children.", "kids worship songs"),
    ("Christmas carols", "Carols about the birth of Jesus.", "christmas carols"),
]

# Gospel music in other languages: (language, YouTube search words)
MUSIC_LANGUAGES = [
    ("English", "gospel music"), ("Spanish, Español", "música cristiana"),
    ("Portuguese, Português", "louvor gospel"), ("French, Français", "chants chrétiens louange"),
    ("German, Deutsch", "christliche Lobpreislieder"), ("Italian, Italiano", "canti cristiani"),
    ("Swahili, Kiswahili", "nyimbo za injili"), ("Yoruba", "yoruba gospel songs"),
    ("Igbo", "igbo gospel songs"), ("Zulu, isiZulu", "zulu gospel songs"), ("Amharic", "amharic mezmur"),
    ("Haitian Creole, Kreyòl", "mizik kretyen kreyol"), ("Tagalog", "tagalog worship songs"),
    ("Korean, 한국어", "찬양"), ("Chinese, 中文", "中文敬拜詩歌"), ("Japanese, 日本語", "賛美歌"),
    ("Hindi, हिन्दी", "hindi christian songs"), ("Arabic, العربية", "ترانيم مسيحية"),
    ("Russian, Русский", "христианские песни"), ("Ukrainian, Українська", "християнські пісні"),
    ("Polish, Polski", "pieśni chrześcijańskie"), ("Dutch, Nederlands", "christelijke liederen"),
    ("Hawaiian", "hawaiian hymns"), ("American Sign Language", "ASL worship songs"),
]
