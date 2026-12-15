"""Traditional Catholic prayers (public-domain English texts)."""

PRAYERS = [
    ("Sign of the Cross", "Basics",
     "In the name of the Father, and of the Son, and of the Holy Spirit. Amen."),
    ("Our Father", "Basics",
     "Our Father, who art in heaven, hallowed be thy name; thy kingdom come, "
     "thy will be done on earth as it is in heaven. Give us this day our daily "
     "bread, and forgive us our trespasses, as we forgive those who trespass "
     "against us; and lead us not into temptation, but deliver us from evil. Amen."),
    ("Hail Mary", "Basics",
     "Hail Mary, full of grace, the Lord is with thee. Blessed art thou among "
     "women, and blessed is the fruit of thy womb, Jesus. Holy Mary, Mother of "
     "God, pray for us sinners, now and at the hour of our death. Amen."),
    ("Glory Be", "Basics",
     "Glory be to the Father, and to the Son, and to the Holy Spirit. As it was "
     "in the beginning, is now, and ever shall be, world without end. Amen."),
    ("Apostles' Creed", "Basics",
     "I believe in God, the Father almighty, Creator of heaven and earth; and in "
     "Jesus Christ, his only Son, our Lord; who was conceived by the Holy Spirit, "
     "born of the Virgin Mary, suffered under Pontius Pilate, was crucified, died, "
     "and was buried. He descended into hell; on the third day he rose again from "
     "the dead; he ascended into heaven, and is seated at the right hand of God "
     "the Father almighty; from thence he shall come to judge the living and the "
     "dead. I believe in the Holy Spirit, the holy Catholic Church, the communion "
     "of saints, the forgiveness of sins, the resurrection of the body, and life "
     "everlasting. Amen."),
    ("Act of Contrition", "Basics",
     "O my God, I am heartily sorry for having offended thee, and I detest all my "
     "sins because of thy just punishments, but most of all because they offend "
     "thee, my God, who art all good and deserving of all my love. I firmly "
     "resolve, with the help of thy grace, to sin no more and to avoid the near "
     "occasion of sin. Amen."),
    ("Morning Offering", "Daily",
     "O Jesus, through the Immaculate Heart of Mary, I offer you my prayers, "
     "works, joys and sufferings of this day for all the intentions of your "
     "Sacred Heart, in union with the Holy Sacrifice of the Mass throughout the "
     "world, in reparation for my sins, for the intentions of all our associates, "
     "and in particular for the intentions of the Holy Father. Amen."),
    ("Grace Before Meals", "Daily",
     "Bless us, O Lord, and these thy gifts, which we are about to receive from "
     "thy bounty, through Christ our Lord. Amen."),
    ("Grace After Meals", "Daily",
     "We give thee thanks, almighty God, for all thy benefits, who livest and "
     "reignest forever and ever. Amen."),
    ("Guardian Angel Prayer", "Daily",
     "Angel of God, my guardian dear, to whom God's love commits me here, ever "
     "this day be at my side, to light and guard, to rule and guide. Amen."),
    ("Prayer to St. Michael", "Daily",
     "St. Michael the Archangel, defend us in battle. Be our protection against "
     "the wickedness and snares of the devil. May God rebuke him, we humbly pray; "
     "and do thou, O Prince of the heavenly host, by the power of God, cast into "
     "hell Satan and all the evil spirits who prowl about the world seeking the "
     "ruin of souls. Amen."),
    ("Come, Holy Spirit", "Daily",
     "Come, Holy Spirit, fill the hearts of thy faithful and kindle in them the "
     "fire of thy love.\n\nV. Send forth thy Spirit, and they shall be created.\n"
     "R. And thou shalt renew the face of the earth.\n\nLet us pray. O God, who "
     "by the light of the Holy Spirit didst instruct the hearts of the faithful, "
     "grant that by the same Holy Spirit we may be truly wise and ever enjoy his "
     "consolations, through Christ our Lord. Amen."),
    ("Eternal Rest", "Daily",
     "Eternal rest grant unto them, O Lord, and let perpetual light shine upon "
     "them. May they rest in peace. Amen. May their souls and the souls of all "
     "the faithful departed, through the mercy of God, rest in peace. Amen."),
    ("The Angelus", "Mary",
     "V. The Angel of the Lord declared unto Mary.\nR. And she conceived of the "
     "Holy Spirit.\nHail Mary…\n\nV. Behold the handmaid of the Lord.\nR. Be it "
     "done unto me according to thy word.\nHail Mary…\n\nV. And the Word was made "
     "flesh.\nR. And dwelt among us.\nHail Mary…\n\nV. Pray for us, O holy Mother "
     "of God.\nR. That we may be made worthy of the promises of Christ.\n\nLet us "
     "pray. Pour forth, we beseech thee, O Lord, thy grace into our hearts, that "
     "we, to whom the Incarnation of Christ thy Son was made known by the message "
     "of an angel, may by his Passion and Cross be brought to the glory of his "
     "Resurrection, through the same Christ our Lord. Amen."),
    ("Memorare", "Mary",
     "Remember, O most gracious Virgin Mary, that never was it known that anyone "
     "who fled to thy protection, implored thy help, or sought thine intercession "
     "was left unaided. Inspired by this confidence, I fly unto thee, O Virgin of "
     "virgins, my Mother. To thee do I come, before thee I stand, sinful and "
     "sorrowful. O Mother of the Word Incarnate, despise not my petitions, but in "
     "thy mercy hear and answer me. Amen."),
    ("Hail, Holy Queen", "Mary",
     "Hail, holy Queen, Mother of mercy, our life, our sweetness and our hope. To "
     "thee do we cry, poor banished children of Eve. To thee do we send up our "
     "sighs, mourning and weeping in this valley of tears. Turn then, most "
     "gracious advocate, thine eyes of mercy toward us, and after this our exile "
     "show unto us the blessed fruit of thy womb, Jesus. O clement, O loving, O "
     "sweet Virgin Mary.\n\nV. Pray for us, O holy Mother of God.\nR. That we may "
     "be made worthy of the promises of Christ."),
    ("Fatima Prayer", "Mary",
     "O my Jesus, forgive us our sins, save us from the fires of hell; lead all "
     "souls to heaven, especially those most in need of thy mercy. Amen."),
    ("Rosary Closing Prayer", "Mary",
     "Let us pray. O God, whose only begotten Son, by his life, death and "
     "resurrection, has purchased for us the rewards of eternal life; grant, we "
     "beseech thee, that meditating upon these mysteries of the most holy Rosary "
     "of the Blessed Virgin Mary, we may imitate what they contain and obtain what "
     "they promise, through the same Christ our Lord. Amen."),
]

PRAYER_TEXT = {name: text for name, _cat, text in PRAYERS}
