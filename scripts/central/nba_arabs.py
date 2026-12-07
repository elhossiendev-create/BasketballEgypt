# -*- coding: utf-8 -*-
"""NBA history: Arabs and Africans in the NBA page (AR+EN).
Sources: Wikipedia 'List of foreign NBA players' (country counts, as of 2024-25)
and Egyptian Streets, 15 Feb 2023 (Arab players). usage: nba_arabs.py ROOT"""
import sys, os
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm', 'pages']
exec(open(os.path.join(sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm',
                       'scripts/central/nba_subpages.py'), encoding='utf-8').read().split('made = []')[0])

AFRICA = [("نيجيريا", "Nigeria", 30), ("السنغال", "Senegal", 14), ("جنوب السودان", "South Sudan", 10),
          ("الكاميرون", "Cameroon", 8), ("جمهورية الكونغو الديمقراطية", "DR Congo", 6), ("مالي", "Mali", 4),
          ("غانا", "Ghana", 3), ("كوت ديفوار", "Ivory Coast", 3), ("مصر", "Egypt", 2), ("الغابون", "Gabon", 2),
          ("غينيا", "Guinea", 2), ("ليبيا", "Libya", 2), ("أوغندا", "Uganda", 2), ("أنغولا", "Angola", 1),
          ("الرأس الأخضر", "Cape Verde", 1), ("ليبيريا", "Liberia", 1), ("السودان", "Sudan", 1),
          ("تنزانيا", "Tanzania", 1), ("تونس", "Tunisia", 1)]

ARABS = [("Rony Seikaly", "لبنان", "ميامي هيت 1988، وبعدها غولدن ستيت ووريورز وأورلاندو ماجيك",
          "Lebanon", "Miami Heat in 1988, then Golden State Warriors and Orlando Magic"),
         ("Alaa Abdelnaby", "مصر", "بورتلاند ترايل بليزرز 1990، وبعدها ميلووكي باكس وبوسطن سلتيكس وساكرامنتو كينغز وفيلادلفيا سفنتي سيكسرز",
          "Egypt", "Portland Trail Blazers in 1990, then Milwaukee Bucks, Boston Celtics, Sacramento Kings and Philadelphia 76ers"),
         ("Abdel Nader", "مصر", "اختاره بوسطن سلتيكس، ولعب بعدها لأوكلاهوما سيتي ثاندر وفينيكس صنز",
          "Egypt", "drafted by the Boston Celtics, then Oklahoma City Thunder and Phoenix Suns"),
         ("Salah Mejri", "تونس", "دالاس مافريكس 2015، وأول تونسي يلعب في الدوري",
          "Tunisia", "Dallas Mavericks in 2015, the first Tunisian to play in the league")]

made = []
made.append(page('p/nba-arabs-africans.html', 'p/nba-arabs-africans.html',
                 'العرب والأفارقة في الدوري الأمريكي | Egy Basketball',
                 'جدول بعدد لاعبي الـNBA من كل دولة أفريقية، وقائمة اللاعبين العرب الذين لعبوا في الدوري الأمريكي لكرة السلة، بمصادر موثقة وأرقام موسم 2024-25.',
                 'العرب والأفارقة في الدوري الأمريكي',
                 ['<p>الصفحة دي بتجمع رقمين: كم لاعب من كل دولة أفريقية وصل للدوري الأمريكي، ومين اللاعبين العرب اللي لعبوا فيه.</p>',
                  '<h2>لاعبون من أفريقيا حسب الدولة</h2>',
                  table(['الدولة', 'عدد اللاعبين'], [(a[0], a[2]) for a in AFRICA] + [('الإجمالي', 94)]),
                  '<p>الأرقام دي من قائمة اللاعبين الأجانب في الدوري، بحسب موسم 2024-25. المجموع الأفريقي 94 لاعبًا، منهم 34 مولودين خارج بلادهم أو مجنّسين.</p>',
                  '<h2>لاعبون عرب في الدوري</h2>',
                  table(['اللاعب', 'الدولة', 'المسيرة'], [(a[0], a[1], a[2]) for a in ARABS]),
                  '<h2>مصر وتونس في الأرقام</h2>',
                  '<p>مصر ليها لاعبين في القائمة، وتونس لاعب واحد. ليبيا كمان ليها لاعبين، والاتنين مولودين في الولايات المتحدة.</p>',
                  '<p><a href="%s">قسم تاريخ الـNBA كامل</a> — <a href="/p/nba-records.html">الأرقام القياسية</a></p>' % HUB_AR]))
made.append(page('en/p/nba-arabs-africans.html', 'p/nba-arabs-africans.html',
                 'Arabs and Africans in the NBA | Egy Basketball',
                 'How many NBA players each African country has produced, and the Arab players who have played in the league, with the sources listed and the 2024-25 figures.',
                 'Arabs and Africans in the NBA',
                 ['<p>This page puts two things side by side: how many players each African country has sent to the NBA, and which Arab players have played in it.</p>',
                  '<h2>Players from Africa, by country</h2>',
                  table(['Country', 'Players'], [(a[1], a[2]) for a in AFRICA] + [('Africa, total', 94)]),
                  '<p>The figures come from the list of foreign NBA players as of the 2024-25 season. The African total is 94 players, 34 of them foreign-born or naturalised.</p>',
                  '<h2>Arab players in the league</h2>',
                  table(['Player', 'Country', 'Career'], [(a[0], a[3], a[4]) for a in ARABS]),
                  '<h2>Egypt and Tunisia in numbers</h2>',
                  '<p>Egypt appears on the list with two players and Tunisia with one. Libya also has two, both born in the United States.</p>',
                  '<p><a href="%s">The full NBA history section</a> - <a href="/en/p/nba-records.html">all-time records</a></p>' % HUB_EN], 'en'))
print('\n'.join(made))
