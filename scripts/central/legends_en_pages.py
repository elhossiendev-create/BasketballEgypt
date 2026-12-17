# -*- coding: utf-8 -*-
"""English versions of the Egyptian basketball legends pages.
Content is a hand-written English rendering of the Arabic profile (not machine output);
source links are carried over from the Arabic page unchanged.
Usage: legends_en_pages.py ROOT slug [slug ...]
"""
import os, re, sys, html, json
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld


ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
SLUGS = sys.argv[2:]
B = 'https://egybasketball.com'
SHELL = ROOT + '/en/p/en-premier-men.html'
E = html.escape

# slug -> dict(name_en, name_ar, cat_en, facts[list], extra[list of (label,value)])
TR = {
 'sami-mansour': dict(
   name_en='Sami Mansour', name_ar='سامي إبراهيم منصور',
   cat_en='Senior (men) — 1952 Olympics and EuroBasket 1953 (FIBA)',
   facts=['Averaged 9.1 points at EuroBasket 1953.', 'Born in 1926.'],
   extra=[]),
 'george-chalhoub': dict(
   name_en='George Chalhoub', name_ar='جورج جان شلهوب',
   cat_en='Senior (men) — 1952 Olympics, 1959 World Championship and EuroBasket 1953 (FIBA)',
   facts=['Averaged 12.2 points at the 1959 World Championship, his best recorded statistical line.',
          'Lived 1931-2014.'],
   extra=[]),
 'ashraf-rabie': dict(
   name_en='Ashraf Rabie', name_ar='أشرف ربيع',
   cat_en='Senior (men) — 2014 World Championship (Wikipedia)',
   facts=['A Smouha player and Egypt international at the 2014 World Championship. Born in 1983.',
          'Born on 16 January 1983 in Aswan, a small forward, and represented Egypt at the 2014 World Championship.'],
   extra=[]),
 'ashraf-sedky': dict(
   name_en='Ashraf Sedky', name_ar='أشرف صدقي',
   cat_en='Senior (men) — 1988 Olympics and 1990 World Championship (FIBA)',
   facts=['Played in 1988, 1990 and 1993. Born in 1968.',
          'Born on 10 March 1968 in Alexandria, 196 cm tall, and represented Egypt at the 1988 Seoul Olympics.'],
   extra=[]),
 'fahti-mohamed-kamel': dict(
   name_en='Fahti Mohamed Kamel', name_ar='فتحي محمد كامل',
   cat_en='Senior (men) — 1972 and 1976 Olympics (FIBA)',
   facts=['Averaged 5.2 points at the 1972 Olympics. Born in 1952.',
          'Born on 24 October 1952, 194 cm tall, played for Zamalek and represented Egypt at the 1972 and 1976 Olympics.'],
   extra=[]),
 'hussain-montassir': dict(
   name_en='Hussain Montassir', name_ar='حسين منتصر',
   cat_en='Senior (men) — 1948 and 1952 Olympics (Wikipedia + FIBA archive)',
   facts=["Part of the generation that won Egypt's first continental medal. Lived 1923-1992.",
          'Played for Zamalek, represented Egypt at the 1948 and 1952 Olympics, and was a member of the Egypt squad that won EuroBasket 1949.'],
   extra=[]),
 'sherif-genedy': dict(
   name_en='Sherif Genedy', name_ar='شريف جندي',
   cat_en='Senior (men) — 2014 World Championship (Wikipedia)',
   facts=['A Gezira player and Egypt international at the 2014 World Championship. Born in 1979.',
          'Born on 3 April 1979, 1.88 m tall, a guard.',
          'Played for Gezira from 2004 to 2014 and represented Egypt at the 2014 World Championship.'],
   extra=[]),
 'zaki-harari': dict(
   name_en='Zaki Harari (Zouzi)', name_ar='زكي حريري (زوزي)',
   cat_en='Senior (men) — 1948 and 1952 Olympics and EuroBasket 1947 (Wikipedia + FIBA)',
   facts=["Captain and playmaker of the Egypt side that won bronze at EuroBasket 1947; L'Équipe named him among the ten best players of the tournament. FIBA records him for the 1952 Olympics only. Lived 1926-1979."],
   extra=[]),
 'kamal-kamel-mohammed': dict(
   name_en='Kamal Kamel Mohammed', name_ar='كمال كامل محمد',
   cat_en='Senior (men) — 1972 Olympics (FIBA)',
   facts=['Averaged 3.1 points at the 1972 Olympics. Born in 1945.',
          'Born on 8 June 1945, 196 cm tall, played for Sporting and carried the Egyptian flag at the opening ceremony of the 1972 Munich Olympics.'],
   extra=[]),
 'robert-makzoumi': dict(
   name_en='Robert Makzoumi', name_ar='روبرت مخزومي',
   cat_en='Senior (men) — 1948 Olympics (Wikipedia + FIBA archive)',
   facts=['Played in 1948. Lived 1918-2006.',
          'Represented Egypt at the 1948 London Olympics; his name appears in the records as Makzoumi, Makzoumé and Magzoumieh, and in Arabic as «روبير مخزومة».',
          'Died on 19 May 2006 in Latakia, Syria.'],
   extra=[]),
 'abdel-meguid-amir': dict(
   name_en='Abdel Meguid Amir', name_ar='عبد المجيد أمير',
   cat_en='Senior (men) — 1984 Olympics (FIBA)',
   facts=["Averaged 7.3 points at the 1984 Olympics, the team's third-highest scorer at the tournament. Born in 1961.",
          'Scored 97 points in 13 games across the 1984 and 1988 Olympics, and played at the 1990 World Championship.'],
   extra=[]),
 'mohamed-hamdi-osman': dict(
   name_en='Mohamed Hamdi Osman', name_ar='محمد حمدي عثمان',
   cat_en='Senior (men) — 1976 Olympics (FIBA)',
   facts=['An Egypt international at the 1976 Montreal Olympics. Born in 1954.',
          'Born on 17 June 1954 in Faqous, Sharqia, 190 cm tall, played for Zamalek and represented Egypt at the 1976 Montreal Olympics.'],
   extra=[]),
 'sayed-tewfik-el-sayed': dict(
   name_en='Sayed Tewfik El-Sayed', name_ar='سيد توفيق السيد',
   cat_en='Senior (men) — 1972 Olympics (FIBA archive + Wikipedia)',
   facts=['An Egypt international at the 1972 Munich Olympics. Born in 1942.',
          'Born on 30 August 1942, 180 cm tall, played for Gezira and represented Egypt at the 1972 Munich Olympics.'],
   extra=[]),
 'mohamed-essam-khaled': dict(
   name_en='Mohamed Essam Khaled', name_ar='محمد عصام خالد',
   cat_en='Senior (men) — 1972 and 1976 Olympics (FIBA)',
   facts=['Averaged 6.9 points at the 1972 Olympics and scored 16 points in a 1976 game. Born in 1951.',
          'Born on 11 January 1951, 190 cm tall, played for Sporting and represented Egypt at the 1972 Munich Olympics.'],
   extra=[]),
 'rami-ibrahim': dict(
   name_en='Rami Ibrahim', name_ar='رامي إبراهيم',
   cat_en='Senior (men) — 2014 World Championship (Wikipedia)',
   facts=['An El Ittihad of Alexandria player and Egypt international at the 2014 World Championship. Born in 1988.',
          'Born on 6 February 1988 in Alexandria, 6 ft 9, a power forward.',
          'Played for Al Ahly, represented Egypt at the 2014 World Championship, and Al Ahly announced his departure.'],
   extra=[]),
 'essameldin-abou-el-nein': dict(
   name_en='Essameldin Abou El-Nein', name_ar='عصام أبو العينين',
   cat_en='Senior (men) — 1984 Olympics (FIBA)',
   facts=['An Egypt international at the 1984 Los Angeles Olympics.',
          'Born on 27 August 1954 in Port Said, 205 cm and 102 kg, played for El Ittihad of Alexandria and represented Egypt at the 1984 Los Angeles Olympics.',
          "The Arabic profile's summary line gives 1958; the documented birth date on the same page is 27 August 1954."],
   extra=[]),
 'awad-abdel-nabi': dict(
   name_en='Awad Abdel Nabi', name_ar='عوض عبد النبي عوض',
   cat_en='Senior (men) — 1972 and 1976 Olympics (FIBA)',
   facts=['Averaged 8.1 points at the 1972 Olympics and scored 22 points in a 1976 game. Born in 1953.',
          'Born on 9 May 1953, 198 cm tall, played for Sporting and represented Egypt at the 1972 Munich and 1976 Montreal Olympics.'],
   extra=[]),
 'hany-moussa': dict(
   name_en='Hany Moussa', name_ar='هاني موسى',
   cat_en='Senior (men) — 1988 Olympics and 1994 World Championship (FIBA)',
   facts=['Averaged 9.3 points at the 1988 Olympics and 6.3 at the 1994 World Championship. Born in 1966.',
          'Born on 19 June 1966 in Cairo, 195 cm and 98 kg, a strong forward, played for Al Ahly and represented Egypt at the 1988 Seoul Olympics.'],
   extra=[]),
 'raymond-sabounghi': dict(
   name_en='Raymond Sabounghi', name_ar='ريمون صابونجي',
   cat_en='Senior (men) — 1952 Olympics and EuroBasket 1953 (FIBA)',
   facts=['Averaged 9.6 points at EuroBasket 1953. Lived 1931-2002.',
          '182 cm tall, represented Egypt at the 1952 Helsinki Olympics and won gold at the 1951 Mediterranean Games in Alexandria.',
          'Died on 20 December 2002 in Queens, New York, having emigrated from Egypt.'],
   extra=[]),
 'ahmed-khalaf': dict(
   name_en='Ahmed Khalaf (Bibo)', name_ar='أحمد خلف «بيبو»',
   cat_en='U16, U17 and U19, then senior — 2015 FIBA U16 AfroBasket, 2016 U17 World Cup (17.0 points) and 2017 U19 World Cup (FIBA)',
   facts=['Averaged 17.0 points and 14.0 rebounds at the 2016 U17 World Cup, and played four AfroBasket editions with the senior national team. Born in 1999.'],
   extra=[]),
 'amr-zahran': dict(
   name_en='Amr Zahran', name_ar='عمرو زهران',
   cat_en='Senior and 3x3 — 2023 3x3 World Cup and 2023 FIBA 3x3 Africa Cup (FIBA)',
   facts=['An African 3x3 champion in 2023 with Egypt, he played the 2023 3x3 World Cup and won the 2023 Basketball Africa League with Al Ahly. Born in 2001.',
          'Born on 6 October 2001 in Cairo, a guard, he plays for Al Ahly and the Egyptian national team.',
          'He was in the Al Ahly squad at the 2023 Basketball Africa League.'],
   extra=[]),
 'laila-khalifa': dict(
   name_en='Laila Khalifa', name_ar='ليلى خليفة',
   cat_en="Senior (women) — 2022 FIBA U18 Women's AfroBasket and 2025 Women's AfroBasket (FIBA)",
   facts=['Averaged 7.3 points at the 2022 U18 Women\'s AfroBasket. Born in 2004.',
          'Born on 12 July 2004, 170 cm, a shooting guard, she plays for El Zohour.',
          'She played three games at the 2025 Women\'s AfroBasket, averaging 6.5 minutes and 2.0 points.'],
   extra=[]),
 'ismail-selim-mohamed': dict(
   name_en='Ismail Selim Mohamed', name_ar='إسماعيل محمد سليم',
   cat_en='Senior (men) — 1972 and 1976 Olympics (FIBA)',
   facts=['Averaged 5.9 points at the 1972 Olympics. Born in 1944.',
          'His full name is Ali Ismail Selim Mohamed; Olympic and FIBA records list him as Ismail Selim.',
          'Born on 8 October 1944, 178 cm and 70 kg, he played for Zamalek.',
          'He represented Egypt at the 1972 Munich Olympics (16th) and the 1976 Montreal Olympics (12th).'],
   extra=[]),
 'farida-abdelnabi': dict(
   name_en='Farida Abdelnabi', name_ar='فريدة عبد النبي',
   cat_en='Senior (women) — 2011 U16 and 2014 U18 AfroBasket, 2015 U19 World Cup and the senior national team (FIBA)',
   facts=['Averaged 11.4 points at the 2011 U16 AfroBasket and 10.7 at the 2025 Women\'s AfroBasket. Born in 1996.',
          'Born on 23 July 1996, 179 cm, a forward, she plays for Al Ahly.',
          'In the 2025-26 season she played four games, averaging 17.3 minutes, 3.8 points and 4.0 rebounds.'],
   extra=[]),
 'mohamed-ismail': dict(
   name_en='Mohamed Ismail', name_ar='محمد إسماعيل',
   cat_en='Senior (men) — 1988 Olympics and 1999 AfroBasket (FIBA)',
   facts=['Averaged 6.4 points at the 1988 Olympics, then came back 11 years later to average 12.0 at the 1999 AfroBasket. Born in 1958, 202 cm.',
          'At the 1988 Seoul Olympics he played seven games, averaging 6.4 points and 4.9 efficiency.',
          'He returned for the 1999 AfroBasket at almost 40: six games, 12.0 points and 18.7 efficiency, one of the longest international careers in Egyptian basketball.'],
   extra=[]),
 'youssef-aboushousha': dict(
   name_en='Youssef Aboushousha', name_ar='يوسف شوشة',
   cat_en='U16, U17 and U19, then senior — 2009 U16 AfroBasket, 2010 U17 World Cup and 2011 U19 World Cup (FIBA)',
   facts=['Averaged 9.9 points at the 2010 U17 World Cup, and played the 2014 and 2023 World Cups with the senior team. Born in 1993.',
          'Born on 9 June 1993 in Alexandria, 1.9 m, a wing, he plays for Ittihad of Alexandria.',
          'He renewed with Ittihad for three seasons in January 2025.'],
   extra=[]),
 'amr-el-gendy': dict(
   name_en='Amr El Gendy', name_ar='عمرو الجندي',
   cat_en='U18 and U19, then senior — 2008 U18 AfroBasket and 2009 U19 World Cup (FIBA)',
   facts=['Averaged 21.8 points at the 2008 U18 AfroBasket and 19.0 at the 2009 U19 World Cup, and was a fixture in the senior national team from 2011 to 2027. Born in 1991.',
          'Born on 14 June 1991 in Cairo, 6 ft 4 in, number 5, he played for Gezira.',
          'He played for Al Ahly and captained the Egyptian national team, and announced his international retirement in 2021.'],
   extra=[]),
 'patrick-gardner': dict(
   name_en='Patrick Gardner', name_ar='باتريك جاردنر',
   cat_en='Senior (men) — 2023 World Cup and 2025 AfroBasket (FIBA)',
   facts=['Egyptian-American, 211 cm, he averaged 8.8 points at the 2023 World Cup and 8.5 at the 2025 AfroBasket. Born in 1999.',
          'Born on 16 June 1999 in Merrick, New York, American-Egyptian, he played at Marist College.',
          'He played for Egypt at the 2023 World Cup and in the 2024 Olympic qualifying tournaments.',
          'FIBA wrote a profile of him under the headline "Egypt\'s New Yorker dreaming of an NBA future".'],
   extra=[]),
 'tamer-moustafa': dict(
   name_en='Tamer Moustafa', name_ar='تامر مصطفى',
   cat_en='Senior (men) — 2009 AfroBasket (FIBA)',
   facts=['Averaged 7.3 points over 12 games at the 2009 AfroBasket. Born in 1982.',
          'Born on 5 July 1982, 185 cm, a point guard, he plays for Talaea El Gaish.',
          'At the 2009 AfroBasket he played 12 games, averaging 7.3 points, 2.1 rebounds and 1.7 assists, with Egypt finishing tenth.',
          'In African club competitions he played four games for Gezira in 2015 (3.0 points) and five for Smouha in 2019 (2.8 points).'],
   extra=[]),
 'omar-samhan': dict(
   name_en='Omar Samhan', name_ar='عمر سمحان',
   cat_en='Senior (men) — joined the national team in 2011 (Wikipedia)',
   facts=['Egyptian-American and a Saint Mary\'s standout, he joined the Egyptian national team in 2011. Born in 1988.',
          'Born on 3 November 1988 in Oakland, California, American-Egyptian, he played at Saint Mary\'s College.',
          'In his final college season he scored 61 points across two NCAA tournament games, including 32 against Villanova, and was the WCC Defensive Player of the Year in 2010.',
          'He played for Egypt, won the Egyptian league title in 2015, and won the Lithuanian and Baltic leagues in 2011.'],
   extra=[]),
 'mohab-yasser': dict(
   name_en='Mohab Yasser', name_ar='مهاب ياسر',
   cat_en='U18 then senior — 2020 FIBA U18 AfroBasket (27.6 points) (FIBA)',
   facts=['Averaged 27.6 points at the 2020 U18 AfroBasket, then moved up to the senior national team with Zamalek. Born in 2002.',
          'Born on 7 June 2002 in Cairo, a shooting guard.',
          "He joined Zamalek's first team in 2018, helped win the club's first BAL title in 2021, and played the 2019 World Cup qualifiers and the 2021 AfroBasket.",
          'His teammate Mostafa Meshaal said in 2021 that he was the future of basketball in Egypt.'],
   extra=[]),
 'mido-taha': dict(
   name_en='Mido Taha', name_ar='ميدو طه',
   cat_en="Men's 3x3 — 2022 3x3 World Cup and 2023 3x3 Africa Cup gold (FIBA 3x3)",
   facts=['Part of the 3x3 generation that played the 2022 World Cup in Antwerp and won 2023 Africa Cup gold, scoring 6 points in the final.',
          'Born on 7 June 1998 in Alexandria; his full name is Mohamed Taha Ibrahim Abdel Rahman Mohamed, and he plays for Ittihad.',
          'He represented Egypt at the 2014 U18 AfroBasket and the U19 World Cup.',
          'His time at Ittihad ended with a back injury, as he said in an interview with FilGoal in June 2025.'],
   extra=[]),
 'abdel-nader': dict(
   name_en='Abdel Nader', name_ar='عبد الرحمن نادر',
   cat_en='Senior (men) — 2016 NBA draftee (FIBA records a card with no national-team games)',
   facts=['Egyptian-American, drafted by Boston in 2016 and a former Oklahoma City player, one of only two Egyptians to play in the NBA. Born in 1993.',
          'Born on 25 September 1993 in Alexandria, 1.96 m, American-Egyptian.',
          'Taken 58th overall in the 2016 draft by the Boston Celtics; he played for the Celtics in 2017-18, Oklahoma City 2018-20 and Phoenix 2020-22, then South East Melbourne in 2023-24, and was the 2017 NBA G League Rookie of the Year.',
          'His paperwork to join the Egyptian national team was completed in 2022.'],
   extra=[]),
 'aya-elfiky': dict(
   name_en='Aya Elfiky', name_ar='آية الفقي',
   cat_en="Senior (women) — 2019 U16 and 2020 U18 AfroBasket, 2021 U19 World Cup (FIBA)",
   facts=["Averaged 8.4 points at the 2019 U16 AfroBasket and played the 2023 Women's AfroBasket. Born in 2003.",
          'Born on 29 March 2003, she plays for Al Ahly as a forward.',
          'Her youth numbers: 8.4 points and 12.2 rebounds at the 2019 U16 AfroBasket, 5.4 points and 8.0 rebounds at the 2020 U18 AfroBasket, 1.9 points and 4.4 rebounds at the 2021 U19 World Cup, and two games with the senior team at the 2023 AfroBasket.'],
   extra=[]),
 'anas-mahmoud': dict(
   name_en='Anas Mahmoud', name_ar='أنس محمود',
   cat_en='U16 and U17 then senior — 2011 U16 AfroBasket, 2012 U17 World Cup and 2023 World Cup (FIBA)',
   facts=['Averaged 12.8 points at the 2023 World Cup; 214 cm, and he played at the University of Louisville. Born in 1995.',
          'Born on 9 May 1995 in Giza, he played college basketball at Louisville.',
          "A 2021 BAL champion with Zamalek and the competition's best defender, in the All-BAL team, Egyptian league MVP in 2021 with three Egyptian league titles.",
          'He moved to Ittihad of Alexandria in October 2022.',
          'At college he made the ACC All-Defensive team in 2018.'],
   extra=[]),
 'armand-catafago': dict(
   name_en='Armand Catafago', name_ar='أرماند كاتافاجو',
   cat_en='Senior (men) — 1948 and 1952 Olympics, 1950 World Cup and EuroBasket 1949 (FIBA)',
   facts=['Averaged 10.2 points at EuroBasket 1949 and played six major tournaments. Lived 1926-2010.',
          'His full name was Gabriel Armand Philippe Catafago, nicknamed "Gaby"; he is the same player listed as «غبريال أرماند كاتافاجو» in the 1949 roster.',
          'Egypt finished fifth at the 1950 World Cup.',
          'His record with Egypt: bronze at EuroBasket 1947, gold at EuroBasket 1949, gold at the 1951 Mediterranean Games, and the 1948 and 1952 Olympics.'],
   extra=[]),
 'mostafa-meshaal': dict(
   name_en='Mostafa Meshaal', name_ar='مصطفى مشعل',
   cat_en='Senior (men) — 2009 AfroBasket (FIBA)',
   facts=['Played 12 games for Egypt at the 2009 AfroBasket. Born in 1986.',
          '1.96 m, a small forward.',
          'His clubs in order: Gezira, then Misr Insurance, then Al Ahly in 2018 on a two-season deal, then Zamalek in 2019 on a two-season deal, then Misr Insurance in 2022-23, then Heliopolis from 2023.',
          'He was in the Zamalek squad that won the first Basketball Africa League in 2021, playing three games at 3.7 points in 6.3 minutes.',
          'He won the 2021 Super League with Zamalek against Ittihad of Alexandria.'],
   extra=[]),
 'el-sayed-abdel-hamid-mobarak': dict(
   name_en='El-Sayed Abdel Hamid Mobarak', name_ar='السيد عبد الحميد مبارك',
   cat_en='Senior (men) — 1972 Olympics (Wikipedia)',
   facts=['An Egypt international at the 1972 Olympics. Born in 1947.',
          "Born on 17 April 1947 in Alexandria, 189 cm, he was one of Zamalek's stars in the early 1970s and represented Egypt at the 1972 Munich Olympics.",
          "After retiring he was more successful as a coach and administrator, with notable spells at Al Masry and Ittihad of Alexandria; he was Ittihad's head coach in the years they won the Egyptian league in the late 1980s and early 1990s, and outside sport worked as a finance and administration manager at a contracting company.",
          'He died on 23 January 2020.'],
   extra=[]),
 'ahmed-yasser-abdelwahab': dict(
   name_en='Ahmed Yasser Abdelwahab', name_ar='أحمد ياسر عبد الوهاب',
   cat_en="Men's 3x3 — 2022 3x3 World Cup (FIBA 3x3)",
   facts=["He was in Egypt's squad at the 2022 3x3 World Cup and also played the 2023 Africa Cup, scoring 7 points in the final.",
          'His full name in FIBA records is Ahmed Yasser Abdel Rahim Abdel Wahab Mohamed, and he is the son of Captain Yasser Abdelwahab.',
          'He appears in 3x3 and 2022 World Cup lists as Ahmed Yasser Mohamed.',
          'Born on 18 June 2001, a small forward, and he played for Zamalek.',
          'He announced his departure from Zamalek basketball in May 2026 in a statement.'],
   extra=[]),
 'hala-elshaarawy': dict(
   name_en='Hala Elshaarawy', name_ar='هالة الشعراوي',
   cat_en='Senior (women) — 2009 U16 AfroBasket, 2011 U19 World Cup and the senior national team 2017-2025 (FIBA)',
   facts=["Averaged 10.1 points at the 2017 Women's AfroBasket, and played in Mozambique and Portugal. Born in 1993.",
          'Born on 18 January 1993 in Giza, 184 cm, a forward.',
          "She played at Saint Peter's University in the United States from 2013 to 2016.",
          'With Egypt: 2009 U16 AfroBasket runners-up, then the 2017 and 2019 AfroBasket (seventh), 2021 (sixth) and 2025 (ninth).',
          'She won bronze in 3x3 at the 2025 Islamic Solidarity Games.',
          'She played for Al Ahly then Sporting, and at the 2025 AfroBasket averaged 3.0 points and 3.7 rebounds a game.'],
   extra=[]),
 'haytham-kamal': dict(
   name_en='Haytham Kamal', name_ar='هيثم كمال',
   cat_en='Senior (men) — 2014 World Cup (Wikipedia)',
   facts=['An Ittihad and Egypt international at the 2014 World Cup, and an Egyptian Cup winner in 2024. Born in 1987.',
          'Born on 17 November 1987 in Alexandria, 2.08 m, a centre.',
          'He played for Sporting then for Ittihad of Alexandria from 2013, and renewed with them for three seasons.',
          "With Ittihad: Egyptian league champion in 2024 and Egyptian Cup winner in 2024, and the league's top scorer in 2021.",
          'His international record: the 2009, 2013, 2015 and 2017 AfroBaskets, the 2014 World Cup and the 2013 Mediterranean Games, averaging 6.8 points and 5.0 rebounds for Egypt.',
          'FIBA featured him in a 2021 qualifiers report: 13 points a game and 6 three-pointers from 14 attempts.'],
   extra=[]),
 'tamara-ibrahim': dict(
   name_en='Tamara Ibrahim', name_ar='تمارا إبراهيم',
   cat_en="Senior (women) — 2022 U18 Women's AfroBasket and 2023 U19 World Cup (FIBA)",
   facts=["Averaged 7.7 points at the 2025 Women's AfroBasket, and plays in Belgium for Kangoeroes Mechelen. Born in 2004.",
          'Born on 26 September 2004, 184 cm, Egyptian-Belgian.',
          "She played the 2023 EuroLeague Women with Kangoeroes Mechelen, and with Al Ahly in the 2024 Women's Africa Champions Cup at 5.5 points and 3.3 rebounds a game, and 9.4 points in the qualifiers.",
          "At the 2025 AfroBasket she played three games at 7.7 points and 3.0 rebounds, after the 2023 U19 World Cup (5.0 points) and the 2022 U18 AfroBasket (7.2 points, 4.7 rebounds)."],
   extra=[]),
 'moamen-abouelanin': dict(
   name_en='Moamen Abouelanin', name_ar='مؤمن أبو العينين',
   cat_en='Senior (men) — 2014 World Cup and the 2007 and 2011 AfroBaskets (FIBA)',
   facts=['An Ittihad and Al Ahly player, and a 2014 World Cup international. Born in 1986.',
          'Born on 25 June 1986 in Alexandria, 1.94 m, a forward.',
          'He moved from Ittihad of Alexandria to Al Ahly in May 2016 on a two-season deal.',
          'He won the 2016 Africa Champions Cup with Al Ahly, beating Libolo in the final, and the 2018 Egyptian Cup, and renewed in March 2018 for four seasons.',
          'He tore his cruciate ligament after joining Al Ahly, recovered and returned, then terminated his contract in June 2019 at his own request to go back to Alexandria, moving to Smouha.'],
   extra=[]),
 'omar-oraby': dict(
   name_en='Omar Oraby', name_ar='عمر عرابي',
   cat_en='U18 and U19 then senior — 2008 U18 AfroBasket, 2009 U19 World Cup and 2023 World Cup (FIBA)',
   facts=['Averaged 11.9 points and 8.4 rebounds at the 2009 U19 World Cup; 218 cm, and a 2023 BAL champion with Al Ahly. Born in 1991.',
          'Born on 8 September 1991 in Cairo, 218 cm; his full name is Omar Tarek Sayed Oraby.',
          'He played at USC, won the 2023 Basketball Africa League with Al Ahly, and has three Egyptian league titles (2017, 2022, 2023) and two Egyptian Cups, was named MVP of the 2023 Cup final, and won the 2021 Arab Clubs Championship.',
          'He averaged 7.1 points and 4.6 rebounds for Egypt.'],
   extra=[]),
 'ramy-gunady': dict(
   name_en='Ramy Gunady', name_ar='رامي جنادي',
   cat_en='Senior (men) — 1999 U19 World Cup and the 2007-2017 AfroBaskets (FIBA)',
   facts=['Averaged 10.6 points at the 2007 AfroBasket and 8.7 in 2009, and played the 1999 U19 World Cup and the 2001 U22 World Cup. Born in 1981.',
          'His full name in FIBA records is Ramy Mohamed Talaat Mohamed Gunady Abdalla; the «Mohamed Talaat» in the middle is not a different player.',
          'Born on 20 December 1981, 185 cm, a point guard.',
          'With Egypt: the 2007 and 2009 AfroBaskets, the 2001 U22 World Cup and the 1999 U19 World Cup.',
          'He left Al Ahly at the end of the 2019-20 season for Al Wehda in Saudi Arabia, and led them to the Saudi league final for the first time in the club history in April 2021.'],
   extra=[]),
 'medhat-youssef-mohamed': dict(
   name_en='Medhat Youssef Mohamed', name_ar='مدحت يوسف محمد',
   cat_en='Senior (men) — EuroBasket 1949, the 1950 World Cup and EuroBasket 1953 (FIBA)',
   facts=['A 1948 and 1952 Olympian according to Wikipedia, he later became president of the Egyptian Basketball Federation. Lived 1927-2001.',
          "He started his career at the Young Men's Muslim Association (YMMA) in Cairo.",
          'After retiring he moved into administration and became president of the Egyptian Basketball Federation in 1988 after the death of Youssef Abou Ouf.',
          'His medals with Egypt: gold at EuroBasket 1949, gold at the 1951 Mediterranean Games, fifth at the 1950 World Cup, the 1948 and 1952 Olympics, and eighth at EuroBasket 1953.'],
   extra=[]),
 'marwan-sarhan': dict(
   name_en='Marwan Sarhan', name_ar='مروان سرحان',
   cat_en='U19 then senior — 2011 U19 World Cup (FIBA)',
   facts=['He led the U18 team to 2010 Africa gold according to Wikipedia, and played the 2011 U19 World Cup. Born in 1992, 203 cm.',
          'Born on 2 May 1992 in Alexandria, 2.03 m, he started at Smouha.',
          'He moved to Al Ahly in August 2021 on a four-year deal after a EGP 4 million buyout.',
          'His titles: the 2023 BAL, four Egyptian league titles (2022, 2023, 2025 and 2026), two Egyptian Cups and two Egyptian Super Cups, and he was named Super Cup MVP twice.',
          'He moved into coaching after his playing career: with the Miami Heat staff in the summer of 2025, then as a head coach at the Portsmouth Invitational before the 2026 draft and at the G League combine.'],
   extra=[]),
 'youssef-abou-ouf': dict(
   name_en='Youssef Abou Ouf', name_ar='يوسف كمال أبو عوف',
   cat_en='Senior (men) — 1948 and 1952 Olympics and the 1950 World Cup (FIBA)',
   facts=['Five major tournaments on record, and 8.2 points at the 1952 Olympics. Lived 1924-1988.',
          'Egypt finished fifth at the 1950 World Cup.',
          'He played the 1948 London and 1952 Helsinki Olympics, was in the Egypt squad that won EuroBasket 1949, and played the 1950 World Cup in Argentina.',
          "He was one of the pillars of the golden era, and played in Egypt's 1950 world military championship win, held at the Agricultural and Industrial Exhibition hall in Gezira in front of King Farouk, who crowned the team.",
          'After retiring he headed the sports authority, and died on 7 March 1988 while president of the Egyptian Basketball Federation.'],
   extra=[]),
 'haytham-elsaharty': dict(
   name_en='Haytham Elsaharty', name_ar='هيثم السحرتي',
   cat_en='Senior (men) — 2007 and 2009 AfroBaskets (FIBA)',
   facts=['Fourteen years at Zamalek according to Wikipedia; 198 cm, a wing. Born in 1985.',
          'Born on 26 August 1985, 1.98 m, a small forward.',
          "He played 14 full years for Zamalek from 2008 to 2021 and captained the team in the 2021 BAL season that Zamalek won as the competition's first champions, then announced his retirement after the 2021 Super League title.",
          'His international numbers: the 2009 AfroBasket, four games, 3.8 points; and the 2007 All-Africa Games, four games, 3.8 points and 2.3 rebounds.',
          'He won the league in 2019 after a 12-year gap and said at the time it was the hardest league in the history of Egyptian basketball.',
          "After retiring he became Zamalek basketball's administrative manager from April 2022."],
   extra=[]),
 'abdel-rahman-hafez-ismail': dict(
   name_en='Abdel Rahman Hafez Ismail', name_ar='عبد الرحمن حافظ إسماعيل',
   cat_en='Senior (men) — 1948 and 1952 Olympics, the 1950 World Cup and EuroBasket 1949 (FIBA)',
   facts=['He averaged 14.0 points at EuroBasket 1949 and 6.3 at the 1950 World Cup. Lived 1923-1984.',
          "Egypt's top scorer at EuroBasket 1949 at 14 points a game, and the tournament's second-highest scorer overall.",
          "He took a physical education degree from King Fouad University, then a master's and a doctorate from Indiana University in 1958, worked as a researcher and professor of physical activity, and coached the basketball team at Purdue University. He died in West Lafayette, where Purdue is.",
          'Egypt finished fifth at the 1950 World Cup.',
          'His international record: bronze at EuroBasket 1947, gold at EuroBasket 1949, gold at the 1951 Mediterranean Games, fifth at the 1950 World Cup, eighth at EuroBasket 1953, and the 1948 and 1952 Olympics.'],
   extra=[]),
 'ehab-amin': dict(
   name_en='Ehab Amin', name_ar='إيهاب أمين',
   cat_en='U16 and U17 then senior — 2011 U16 AfroBasket, 2012 U17 World Cup and the 2015-2025 AfroBaskets (FIBA)',
   facts=['Averaged 18.3 points at the 2011 U16 AfroBasket, 15.7 at the 2012 U17 World Cup and 19.4 at the 2023 World Cup. Born in 1995.',
          'Born on 1 August 1995 in Alexandria, 1.93 m, and he played at the University of Oregon.',
          'He has four Egyptian league titles (2013, 2022, 2023 and 2025), was named league MVP three times (2022, 2023 and 2025), won the 2023 Basketball Africa League, made the 2024 All-BAL second team, and was MVP of the 2021 Arab Championship.',
          'He led the 2023 World Cup in steals, and was named MVP of the 2011 U16 and 2012 U18 AfroBaskets.',
          'He averaged 13.6 points and 4.3 rebounds for Egypt.'],
   extra=[]),
 'assem-marei': dict(
   name_en='Assem Marei', name_ar='عاصم مرعي',
   cat_en='U19 then senior — 2011 U19 World Cup and the 2023 World Cup (FIBA)',
   facts=['Averaged 18.5 points and 12.3 rebounds at the 2011 U19 World Cup, third-best scorer in the tournament; he has played professionally in Germany, Turkey, Bulgaria and Lebanon, and now in South Korea. Born in 1992.',
          "Born on 16 June 1992 in Giza, 2.06 m, and the son of Ahmed Marei, Egypt's centre in the 1980s.",
          'He started at Zamalek, joined the national team at 16, and played the 2011, 2013 and 2015 AfroBaskets.',
          'He led the 2013 AfroBasket in rebounds at 11.6 a game and made the tournament team.',
          'His senior international averages are 10.1 points and 8.3 rebounds, and 18.5 points and 12.3 rebounds at youth level.',
          'His titles: 2019 Turkish league MVP, 2025 Korean league champion with Changwon, 2025 BAL champion with Al Ahly Libya where he led the tournament in rebounds, and a standout in the German league.'],
   extra=[]),
 'nadine-mohamed': dict(
   name_en='Nadine Mohamed', name_ar='نادين محمد',
   cat_en="Senior (women) — 2021 and 2023 Women's AfroBaskets (FIBA)",
   facts=["Averaged 21.0 points at the 2023 AfroBasket over three games and 16.8 in 2021. Born in 1998.",
          'Born on 21 January 1998, 180 cm; she came up at Al Ahly then moved to the United States, where in her first college season she won player of the year, was shortlisted in the top five, made the second team, and became the all-time leading scorer at UNC Greensboro.',
          'Al Ahly signed her in September 2020, and she won the Egyptian Super Cup in January 2021, the league and the Egyptian Cup with them.',
          'She was the top scorer of the 2021 AfroBasket in Cameroon with 101 points in six games, including 29 against Angola in an 82-76 Egypt win, and Egypt finished sixth, their best placing since 1977.',
          'She is the daughter of Mohamed El-Selaawy, a former Egypt star, her brother Ahmed El-Selaawy plays for Al Ahly, and she has also played for Egypt in 3x3.'],
   extra=[]),
 'wael-badr': dict(
   name_en='Wael Badr', name_ar='وائل بدر',
   cat_en='Senior (men) — the 1999, 2001, 2007, 2009 and 2013 AfroBaskets and the 2014 World Cup (FIBA)',
   facts=["Averaged 9.3 points at the 2009 AfroBasket, and is now Zamalek's head coach. Born in 1978.",
          'Born on 1 December 1978, 193 cm, a guard.',
          'His clubs: Zamalek, then Gezira from 2009 to 2012, then Sporting of Alexandria from 2012 to 2015.',
          'He won the Egyptian league three times: 2011 with Gezira, and 2013 and 2015 with Sporting.',
          'He was named league MVP in 2009 and won AfroBasket silver in 2013 in Abidjan.',
          'With Egypt: the 2007, 2009 and 2013 AfroBaskets and the 2014 World Cup in Spain; in 2009 he averaged 10.6 points and 3.1 assists.',
          'After retiring: assistant coach at Zamalek in 2017, then head coach of Zamalek from December 2023, still in the job as of January 2026.'],
   extra=[]),
 'albert-fahmy-tadros': dict(
   name_en='Albert Fahmy Tadros', name_ar='ألبير فهمي تادرس',
   cat_en='Senior (men) — 1936, 1948 and 1952 Olympics and EuroBasket 1947 and 1949 (FIBA)',
   facts=['A EuroBasket 1949 champion and 1947 bronze medallist, with seven continental and Olympic tournaments on FIBA record. Lived 1914-1993.',
          'He started at the Mokhtalat club, which became Farouk club and then Zamalek.',
          'He is the only Egyptian player to have represented Egypt at three Olympics: 1936, 1948 and 1952.',
          'He captained Egypt to the 1949 European title and played the first World Cup in Argentina in 1950.',
          'He led the military national team to the world military championship, for which King Farouk honoured him in 1949.',
          'Egypt finished fifth at the 1950 World Cup.'],
   extra=[]),
 'ashraf-el-kordy': dict(
   name_en='Ashraf El-Kordy', name_ar='أشرف الكردي',
   cat_en='Senior (men) — 1988 Olympics and the 1990 and 1994 World Cups (FIBA)',
   facts=['Averaged 14.0 points at the 1990 World Cup, among the highest in the national team history. Born in 1967.',
          'At the 1988 Seoul Olympics he played five games at 22.2 minutes, 7.2 points and 3.4 rebounds a game.',
          'At the 1992 African Championship in Egypt he averaged 21.9 points, including 52 points against Mali in the third-place game that Egypt won 97-81 to take bronze.',
          'His record with Egypt from 1988 to 1994: the 1990 and 1994 World Cups, AfroBasket silver in 1989 in Angola, bronze in 1992 in Egypt and silver in 1993 in Kenya.'],
   extra=[]),
 'abdel-azim-ashry': dict(
   name_en='Abdel Azim Ashry', name_ar='عبد العظيم عشري',
   cat_en='Senior (men), then administrator — player, referee and official (Wikipedia; no FIBA player record)',
   facts=['A player, referee and official who received the Olympic silver order in 1985. Lived 1911-1997.',
          'He was president of the Egyptian Olympic Committee from 1978 to 1985 and of the Egyptian Basketball Federation from 1985 to 1988.',
          'He played in the Egyptian league in the 1930s and 1940s, then became an international referee from 1947.',
          'He officiated major finals: the 1948 London Olympic final between the USA and France, the 1950 World Cup final in Buenos Aires between Argentina and the USA, the 1952 Helsinki Olympic final between the USA and the USSR, and the 1954 World Cup final in Rio between the USA and Brazil.',
          'In administration: treasurer of the Egyptian federation in 1955, vice-president in 1971, and president of the Egyptian Olympic Committee from 1978 to 1985.',
          "He was secretary-general of FIBA Africa from 1965 until his death in 1997, and a member of FIBA's central board.",
          'He received the FIBA Order of Merit in 1997, entered the FIBA Hall of Fame in 2007, and was awarded the Olympic silver order in 1985.'],
   extra=[]),
 'talaat-guenidi': dict(
   name_en='Talaat Guenidi', name_ar='طلعت جنيدي',
   cat_en='Senior (men) — 1972 Olympics (Wikipedia)',
   facts=["An Egypt international at the 1972 Munich Olympics. Lived 1943-2024. FIBA's 1972 roster lists «Mohamed Talaat», and his full name is Mohamed Talaat Guenidi, so he is the player in question.",
          'Born on 26 November 1943 in Cairo, 189 cm, and died in February 2024.',
          'He played for Gezira then Zamalek.',
          'He represented Egypt at the 1972 Munich Olympics (Egypt 16th) and retired straight after.',
          'After retiring he coached the Egyptian national team, then coached at universities in Saudi Arabia, moved into administration at club, regional and federation level, and headed the sports sector at the Ministry of Youth and Sports in the early 2000s.'],
   extra=[]),
 'abdel-hadi-el-gazzar': dict(
   name_en='Abdel Hadi El-Gazzar', name_ar='عبد الهادي أحمد الجزار',
   cat_en='Senior (men) — 1984 Olympics (Olympedia + Wikipedia)',
   facts=['Born on 16 July 1960, 194 cm and 80 kg, and he represented Egypt at the 1984 Los Angeles Olympics, where Egypt finished 12th.',
          'Published sources on him are few; this file collects what they establish.',
          'Still open: his club and domestic career, his AfroBasket and Arab tournament record, and his game-by-game numbers at the 1984 Olympics from FIBA records.'],
   extra=[]),
 'ahmed-sherif-fouad-aboulkheir': dict(
   name_en='Ahmed Sherif Fouad Aboulkheir', name_ar='أحمد شريف فؤاد أبو الخير',
   cat_en='Senior (men) — 1972 Olympics (Wikipedia)',
   facts=['An Egypt international at the 1972 Munich Olympics. Lived 1947-2021.',
          'He was the son of Fouad Aboulkheir of the 1949 generation, and the brother of Amr Aboulkheir and Dr Magdy Aboulkheir.',
          "He played in Ittihad of Alexandria's golden generation, represented Egypt at the 1972 Munich Olympics, sat on Sporting's board from 1975 to 1977, coached Ittihad's basketball team and won the Arab Championship with them in the 1990 season.",
          "He was also one of Egypt's leading golfers, won the Egyptian Open in the 1970s, represented Egypt internationally and ran the juniors at the Egyptian golf federation; his son Teimour is vice-president of the golf federation.",
          'He died in Alexandria on 27 July 2021 aged 74, and Ittihad, under Mohamed Meselhy, mourned him.'],
   extra=[]),
 'meral-abdelgawad': dict(
   name_en='Meral Abdelgawad', name_ar='ميرال عبد الجواد',
   cat_en="Senior (women) — 2016 U18 Women's AfroBasket, 2017 U19 World Cup (17.4 points) and the senior national team (FIBA)",
   facts=['Averaged 17.4 points at the 2017 U19 World Cup and 13.3 at the 2025 AfroBasket, and played college basketball at Western Kentucky. Born in 1998.',
          'Born on 13 November 1998 in Cairo, 183 cm, a wing.',
          'She was named MVP of the 2016 U18 AfroBasket hosted in Cairo, and at the 2017 U19 World Cup in Italy averaged 17.4 points, 4.7 rebounds and 5.1 assists.',
          'Her scholarship story: Western Kentucky coach Greg Collins saw her in Italy in 2017 and offered her a scholarship; she turned it down at first and enrolled at an Egyptian university, then went two years later, and after the first practice the coach said she would start, and she did not come off the bench for two seasons.',
          'Her international averages: 11.1 points at the 2017 AfroBasket, 6.5 in 2019, 15.0 in the 2021 qualifiers and 14.0 in 2023, for a career 10.8 points, 3.4 rebounds and 3.0 assists.',
          'The US embassy in Cairo praised her in February 2021.'],
   extra=[]),
 'hagar-amer': dict(
   name_en='Hagar Amer', name_ar='هاجر عامر',
   cat_en='Senior (women) — 2009 U16 AfroBasket, 2011 U19 World Cup (19.3 points) and the senior national team (FIBA)',
   facts=['Averaged 19.3 points at the 2011 U19 World Cup, was MVP of the 2022 Africa Champions Cup, and captains Sporting. Born in 1993.',
          'Born on 10 November 1993, 184 cm, number 14.',
          'She joined Sporting in 2019 after a break from the game through pregnancy, and Sporting won the 2020-21 Super League 3-2 over Al Ahly with her named MVP of the final series.',
          "In 2022 she won the first African clubs title in the history of Egyptian clubs and made the tournament's best team.",
          "In 2023 she won the second African title in a row in Alexandria, making Sporting the first Egyptian club to win it twice in a row, beating Kenya's KPA 103-59.",
          'In December 2025 she won the third African title with Al Ahly on loan, becoming the first Egyptian woman to win the African clubs championship three times, and was named best player at the power forward position and the best rebounder of the tournament.',
          'In 2026 she completed a domestic treble with Sporting (league, Super Cup and Egyptian Cup), then won the Arab clubs championship in Alexandria and was named its MVP, with a fourth African title her stated goal.'],
   extra=[]),
 'abdel-kader-rabieh': dict(
   name_en='Abdel Kader Rabieh', name_ar='عبد القادر أحمد ربيعة',
   cat_en='Senior (men) — 1984 Olympics (Olympedia + Wikipedia)',
   facts=['A centre who played for Egypt at the 1984 Los Angeles Olympics, and died in 2010 aged 52.',
          'Born on 7 July 1958 in Kafr Abrash, Sharqia, 205 cm and 85 kg.',
          "He played in the men's basketball tournament at the 1984 Los Angeles Olympics, where Egypt finished 12th.",
          'Still open: his club and domestic career, his continental record with Egypt in the 1980s, and his Olympic numbers from FIBA records.'],
   extra=[]),
 'tarek-el-sabbagh': dict(
   name_en='Tarek El-Sabbagh', name_ar='طارق الصباغ',
   cat_en='Senior (men) — 1984 Olympics (Olympedia + Wikipedia + Youm7)',
   facts=["An Ittihad of Alexandria player and Egypt international at the 1984 Los Angeles Olympics, who later worked in the club's youth sector.",
          'Born on 6 September 1957 in Alexandria, 175 cm and 75 kg.',
          "He played in the men's basketball tournament at the 1984 Los Angeles Olympics, where Egypt finished 12th.",
          "On 10 May 2018 the Ittihad board appointed him head coach of the club's basketball youth sector, alongside Dr Asaad El-Kiki as sector head.",
          'Still open: his years at Ittihad and his titles there, his continental record with Egypt, and his Olympic numbers from FIBA records.'],
   extra=[]),
 'soraya-degheidy': dict(
   name_en='Soraya Degheidy', name_ar='ثريا محمد (سورايا دغيدي)',
   cat_en='Senior (women) — 2011 U16 AfroBasket then the senior national team 2015-2023 (FIBA)',
   facts=['Averaged 18.0 points at the 2011 U16 AfroBasket, 15.3 at the 2017 AfroBasket over 12 games, and 15.2 in 2021. Born in 1995.',
          'Born on 16 July 1995 in Cairo, 173 cm; she started basketball and tennis at eight at El Shams club, and graduated from the faculty of administrative sciences at October University in 2017.',
          'With El Shams: MVP and best wing at the 2015 Arab clubs championship, then best playmaker and best three-point shooter at the 2017 Arab championship with Sporting.',
          'With Al Ahly from the 2018-19 season: three Super League titles, two Egyptian Cups, five league titles, two Egyptian Super Cups, bronze at the 2019 Africa Champions Cup, and top scorer of the 2019 Arab championship.',
          'The first Egyptian woman to win an individual title at an African championship: top scorer of the 2019 AfroBasket in Senegal with 85 points. She also won 2019 3x3 Africa gold in Uganda beating Mali 18-15, taking MVP and top scorer with 48 points, made the world top ten 3x3 players in 2019 and Africa\'s best players of the decade in 2020, and FIBA nicknamed her "the Cleopatra of Egyptian basketball".',
          'Her FIBA tournament averages: 15.3 points at the 2017 AfroBasket, 14.2 in 2019 and 15.2 in 2021, for a career 12.8 points, 2.3 rebounds and 3.0 assists.',
          'She tore her cruciate ligament in October 2021, Al Ahly renewed her in April 2022 for four seasons to 2026, she was out for more than a year and three months to have her first child, and she denied retiring in June 2025.',
          'A new cruciate injury in November 2026 was confirmed by scans as a torn anterior cruciate ligament.'],
   extra=[]),
 'adel-abdelfattah': dict(
   name_en='Adel Abdelfattah', name_ar='عادل عبد الفتاح',
   cat_en='Senior (men), then coach — Zamalek player and coach (published sources)',
   facts=['A name tied to the history of Zamalek basketball as a player and then a coach. This file is short because it records only what published sources say.',
          'He played for Zamalek from 1964 to 1974, then coached the club from 1974 to 1981, according to a profile published on the E3raf Aktar site, a weak source that needs a second one.',
          'He coached the senior national team in 1981 according to the same profile.',
          '2005: the Jordanian newspaper Al-Rai reported that he took charge of the Arena club basketball team.',
          '2006: the UAE newspaper Al-Ittihad reported that the Egyptian Basketball Federation appointed him head coach of the senior national team.',
          "September 2012: the Zamalek News site described him as head of the club's basketball department.",
          'In 2021 Hussein Labib honoured him as one of the founders of Zamalek basketball (Mobtada).',
          'Still open: his date and place of birth, his playing and coaching years at Zamalek from a second source, his list of titles, his national team record, any family link to Ahmed Adel Abdelfattah, and a documented archive photo.'],
   extra=[]),
 'raneem-elgedawy': dict(
   name_en='Raneem Elgedawy', name_ar='رنيم الجداوي',
   cat_en='Senior (women) — 2013 U16 AfroBasket, then U17, U18 and U19, then the senior national team 2015-2025 (FIBA)',
   facts=['Averaged 20.3 points and 10.0 rebounds at the 2025 AfroBasket and 18.0 at the 2015 U19 World Cup; she is the first Egyptian woman in a European clubs competition, the EuroCup with Celje. Born in 1997.',
          'Under the name Raneem Mohamed in 3x3 records: 23 points at the 2023 3x3 Africa Cup in Cairo, and a place in the tournament team with Egypt taking silver.',
          'Born on 24 February 1997 in Alexandria, 193 cm, a power forward, and also known as Raneem Mohamed, which is the same player and not another one.',
          'She started at Sporting of Alexandria until 2021, then moved to Al Ahly on a four-year deal.',
          "At Western Kentucky: 9.0 points and 7.1 rebounds as a freshman, winning Conference USA Freshman of the Year, then 17.6 points and 11.0 rebounds in her third year to join the 1,000-point club and finish her college career on 1,346 points, 23rd in the university's history, then 20.9 points and 12.1 rebounds in 16 games in her fourth year.",
          'She went undrafted in the 2022 WNBA draft.',
          "With Egypt: the 2015, 2019, 2021 and 2023 Women's AfroBaskets, and she was fourth in scoring at the 2021 tournament with 89 points as Egypt finished sixth.",
          'In 3x3: 2022 Africa Cup gold and 2023 silver, and she played the 2023 3x3 World Cup.',
          'She was named MVP of the Africa Champions Cup in December 2025 when Al Ahly won it, then was loaned for one season to Slovenian side Cinkarna Celje in 2026/27 to become the first Egyptian in the EuroLeague, and renewed with Al Ahly before travelling to guarantee her return.'],
   extra=[]),
 'abdel-moneim-wahby': dict(
   name_en='Abdel Moneim Wahby', name_ar='عبد المنعم وهبي',
   cat_en='Senior (men) — 1936 Olympics and EuroBasket 1937 (FIBA)',
   facts=['An Al Ahly player and Egypt international, referee at the 1948 and 1952 Olympics, president of the Egyptian federation 1972-1985, FIBA president 1968-1976, and a 2007 FIBA Hall of Fame inductee as a contributor. Lived 1911-1988.',
          "He founded Al Ahly's basketball team in 1931, the first in the club's history.",
          'He was the first Egyptian referee to officiate a World Cup final in any sport: the 1950 World Cup final between the USA and Argentina. He also officiated the 1952 Helsinki Olympic final between the USA and the USSR and the 1952 tournament final between Argentina and Uruguay.',
          'He founded FIBA Africa in 1961, and in 1964 persuaded the FIBA general assembly to give Africa two places at the World Cup and the Olympics.',
          'He was elected FIBA president in 1968 in Mexico City, the fourth in its history, and re-elected in 1972 in Munich.',
          'He was the first sports minister in Egypt in 1972, president of the Supreme Council for Sports by presidential decree in November 1971, and president of the Egyptian Olympic Committee from 10 January 1972 to 1974.',
          'He received the Olympic silver order in 1981 and entered the FIBA Hall of Fame in 2007.',
          "His wife Dr Nafisa El-Ghamrawy was the first Egyptian long-distance swimmer in the 1930s and founded Al Ahly's first women's volleyball and basketball teams and the first deanship of the faculty of physical education for girls. His personal archive burned in the old governorate building."],
   extra=[]),
 'alain-attalah': dict(
   name_en='Alain Attalah', name_ar='ألان عطا الله',
   cat_en='Senior (men) — 1984 and 1988 Olympics, then a coach in Switzerland (Olympedia + Wikipedia)',
   facts=['An Egypt international at the 1984 and 1988 Olympics who has coached professionally in Europe and since 2022 has led Lions de Genève in the Swiss league.',
          'His full name is Alain Pierre Joseph Attalah.',
          'Born on 5 October 1964 in Alexandria according to Wikipedia, while Olympedia records 15 October 1964, so the day is disputed between the two sources.',
          '188 cm and 88 kg, a guard.',
          'He played at the 1984 Los Angeles and 1988 Seoul Olympics, where Egypt finished 12th both times.',
          'Wikipedia records his best Olympic line as 22 points and 5 assists in the 1988 game against Brazil that Egypt lost 85-138.',
          "Wikipedia lists him among Egypt's 1990 World Cup players; his game record there has not been checked against FIBA.",
          "Coaching: Denmark's Stevnsgade in 2013-14 and 2016-17, and SISU Copenhagen in 2015-16; he won the Swiss NLB second-division title in 2018; head coach of Swiss club BBC Nyon from 2018 to 2022, then head coach of Lions de Genève in the Swiss SBL from 2022.",
          "He also coached Denmark's U18 national team from 2004 to 2016."],
   extra=[]),
 'ahmed-marei': dict(
   name_en='Ahmed Marei', name_ar='أحمد مرعي',
   cat_en='Senior (men) — 1984 Olympics, then coach of Egypt and Zamalek (Olympedia + Wikipedia + FilGoal)',
   facts=['An Egypt international at the 1984 Los Angeles Olympics who became one of the most successful club coaches in Egyptian basketball and coached the national team from 2019 to 2021.',
          'Born on 5 January 1959, 194 cm and 83 kg.',
          'He played at the 1984 Olympics, where Egypt finished 12th.',
          'He is the father of Assem Marei, the current Egypt international.',
          'He took charge of the senior national team in December 2019 and stepped down on 20 October 2021; his last competition was the 2021 AfroBasket, where Egypt finished 11th of 16 teams.',
          'On 28 May 2022 Zamalek appointed him head coach in place of the American Will Voigt.',
          'He had previously coached Gezira, Sporting and Ittihad of Alexandria, and clubs in Qatar and the UAE.',
          'His titles as a coach, per FilGoal in May 2022: with Gezira five league titles and two second-tier league titles; with Sporting three league titles, two second-tier titles and five consecutive Egyptian Cups; with Ittihad of Alexandria the league, the second-tier league, the Super Cup, the Egyptian Cup and the Arab Championship.',
          "With Zamalek he finished third at the 2022 BAL by beating Cameroon's FAP, then was dismissed in December 2023 and replaced by Wael Badr."],
   extra=[]),
 'hesham-abou-serai': dict(
   name_en='Hesham Abou Serai', name_ar='هشام أبو سريع',
   cat_en='Senior (men) — 1994 World Cup and the 1993 AfroBasket (FIBA)',
   facts=['A Zamalek playmaker who played for Egypt at the 1994 World Cup. Born on 6 April 1969 (FIBA).',
          'Zamalek fans know him as the magician of Egyptian basketball.',
          'At the 1994 World Cup in Canada he wore number 12, played eight games in 214 minutes and scored 48 points at 6.0 a game, shooting 15 of 38 from the field (39.5%), 5 of 15 from three (33.3%) and 13 of 19 from the line (68.4%), with 25 rebounds (3.1), 13 assists (1.6) and nine steals. Egypt finished 14th.',
          'He played 28 minutes for 9 points on 4-of-7 shooting against Puerto Rico on 4 August 1994, and 37 minutes for 12 points against Cuba on 12 August.',
          'FIBA records six games and 4.8 points a game for him at the 1993 AfroBasket.',
          'Afrobasket records Zamalek winning the African Champions Cup in Cairo in 1992 and reaching the 1998 final, but no published roster proves he was in either squad, so no title is credited to him here.'],
   extra=[]),
 'ahmed-adel-abdelfattah': dict(
   name_en='Ahmed Adel Abdelfattah', name_ar='أحمد عادل عبد الفتاح',
   cat_en='Coach and administrator — Zamalek basketball (published sources)',
   facts=['His name has appeared in Zamalek basketball for more than ten years in different roles: coach and head coach, then head of the youth sector, then board member in charge of the game.',
          'Roles on record: first-team coach then head coach (2012-13), head of the basketball youth sector (2016), board member (2019), basketball supervisor then head of the basketball department (2022), and head of the first-team delegation in Rwanda (2022).',
          '21 December 2012: the Zamalek board under Mamdouh Abbas promoted him from assistant coach to head coach of the basketball team, succeeding the Serbian Misha (El Watan).',
          "May 2013: he announced the Zamalek squad for the UAE youth tournament of 18-26 May (Zamalek Today). On 24 June 2013 El Watan published the club's technical staffs, listing him as basketball head coach, with General Sabry Serag as department head.",
          '12 June 2016: Enfrad reported his appointment as head of the Zamalek basketball youth sector.',
          '15 August 2019: he was the first to file papers for the supplementary board elections. On 8 September 2019 Youm7 reported that the general assembly confirmed him as a board member.'],
   extra=[]),
 'ismail-ahmed-somaa': dict(
   name_en='Ismail Ahmed (Somaa)', name_ar='إسماعيل أحمد «سمعة»',
   cat_en='Senior (men) — Egyptian-Lebanese professional since 1993, Guinness record holder (FIBA + Ici Beyrouth)',
   facts=['Ismail Ahmed, known as «Somaa» and as «the Egyptian Pharaoh», is an Egyptian-Lebanese player who turned professional in 1993 with Ittihad of Alexandria and is still playing. In 2026 he entered Guinness World Records as the oldest player to record a triple-double in an official game.',
          'Born on 23 September 1976 (FIBA), in Alexandria (Wikipedia); he holds Egyptian and Lebanese nationality (Ici Beyrouth).',
          'FIBA lists him at 202 cm; other sources give higher numbers, so the FIBA figure is used here with the difference noted.',
          "On 24 May 2026, in Al Riyadi Beirut's game against Hoops, he scored 21 points, 13 rebounds and 14 assists in 40 minutes 29 seconds at the age of 49 years and 243 days, becoming the oldest player to record a triple-double in an official men's game (Ici Beyrouth and Goal). He received the Guinness certificate during the break of the decisive Lebanese league final against Al-Hikma, which Al Riyadi won 100-79.",
          'No Guinness page for the record was found at the time of publishing.',
          '10 January 2020: Ittihad of Alexandria signed him from Al Riyadi (Kooora). In September 2020 the basketball federation named him best player of a final.'],
   extra=[]),
 'medhat-warda': dict(
   name_en='Medhat Warda', name_ar='مدحت وردة',
   cat_en='Senior (men) — AfroBasket 1975 and 1983 titles and the FIBA Hall of Fame 2019 (FIBA + Olympedia)',
   facts=['Mohsen Medhat Ragab Warda, known as Medhat Warda, played for Ittihad of Alexandria and for Egypt in the 1970s and 1980s, and was in the FIBA Hall of Fame class of 2019.',
          'Born on 1 November 1955 in Alexandria, 185 cm and 75 kg.',
          'FIBA lists him as a centre on the honorees card but describes him as a point guard in the text, so his position is disputed within the same source.',
          'FIBA records his club spell as 1980-1987, while the article says he joined the club at 17, so his club start predates 1980.',
          'He took up basketball in 1970 at 15 after watching the 1970 AfroBasket semi-final in Alexandria, where Egypt played as the United Arab Republic and beat Tunisia; before that he was Egyptian swimming champion three years in a row, 1966-1968.',
          'He played for Ittihad and then for Egypt at 18. Ittihad won six consecutive league titles from 1982 to 1987.',
          "With Egypt: AfroBasket gold in 1975 and 1983, silver in 1981 and 1987 and bronze in 1978 and 1985, six continental podium finishes; 1975 and 1983 were Egypt's last continental titles as of 2019.",
          'He also won the 1974 and 1987 Arab Championship for national teams.'],
   extra=[]),
 'ahmed-orabi': dict(
   name_en='Ahmed Oraby (Shawkat)', name_ar='أحمد عرابي «شوكت»',
   cat_en='Senior (men), then youth-sector manager — Zamalek and Egypt (FIBA + published reports)',
   facts=["Ahmed Oraby, known as «Shawkat», is a former Zamalek and Egypt player who works in the club's basketball youth sectors. Most of the material on him comes from his own account in a TV interview, so what he said without an independent source is marked here as his account and unverified.",
          'FIBA records him as Ahmed Oraby Ahmed; he was born in 1973 in Suez according to the material supplied, and wore number 13 according to his own account.',
          "FIBA lists him among Egypt's players at the 1999 AfroBasket in Angola (29 July to 6 August). Egypt finished third, beating Mali 75-63 in the third-place game after winning all five group games and losing 54-69 to Nigeria in the semi-final.",
          'On 18 September 2019 Zamalek appointed him head of the basketball youth sector in place of Ahmed Adel Abdelfattah, who had won a board seat.',
          'The material supplied says he played seven games at the 1999 AfroBasket at 5.6 points and a 9.1 rating; his individual FIBA page could not be opened to confirm those numbers.'],
   extra=[]),
 'nabil-bekhit': dict(
   name_en='Nabil Bekhit', name_ar='نبيل بخيت',
   cat_en='Al Ahly player and coach, later youth-sector manager (published sources)',
   facts=["A former Al Ahly player, coach and youth-sector official. The material on him comes from his own interview on the club's official site and from press reports, so personal claims are marked as his account where no independent record was found.",
          'His English name in the material is Nabil Mohamed Bekhit; his brother Khaled Bekhit is a former Al Ahly player and coach. No published date of birth was found.',
          "In an interview on the club's official site on 25 April 2018, for its 111th anniversary, he said he joined Al Ahly in 1974, came through the youth sector and played for the first team until he retired in 1988.",
          'According to his career document he also played for the senior national team, the universities team and the military team, and won the league and the Egyptian Cup as a player, without years.',
          '15 May 2009: Al Ahly beat Ittihad of Alexandria 66-57 in the Egyptian Cup final at the Cairo Stadium indoor hall. His name as head coach in that game appears in a fan-forum post, not in the Youm7 report that was opened, so it is treated as attributed to the forum.'],
   extra=[]),
 'samir-gouda': dict(
   name_en='Samir Gouda', name_ar='سمير جودة',
   cat_en='Senior (men) — 1994 World Cup, 1993 AfroBasket and professional clubs (FIBA)',
   facts=['A centre who played for Egypt at the 1994 World Cup, played professionally in several countries, played for Zamalek and Al Ahly, and later coached at Zamalek.',
          'FIBA records him as Samir Mahmoud Ahmed Gouda, born on 3 May 1972, 217 cm (Wikipedia says 218 cm).',
          'At the 1994 World Cup in Canada he wore number 14 and played eight games in 242 minutes, scoring 110 points at 13.8 a game with 65 rebounds (8.1) and four assists (0.5). FIBA ranks him 23rd in tournament scoring and seventh in rebounds. He scored 20 points and 11 rebounds against South Korea on 11 August and 24 points and 16 rebounds against Korea on 13 August. Egypt finished 14th.',
          'FIBA records six games and 10.2 points a game for him at the 1993 AfroBasket.',
          'Zamalek basketball head Yasser Abdelwahab said in May 2021 that he and Samir Gouda were in the 1992 squad that won the African title (Watani); the official roster has not been checked.',
          'In 1995-96 he played for Aris Thessaloniki in the Korac Cup: six games, 49 points, 28 rebounds and one assist.'],
   extra=[]),
 'ali-el-ganainy': dict(
   name_en='Ali El-Ganainy', name_ar='علي الجنايني',
   cat_en='Coach — Zamalek and the El Shams youth sector (published sources)',
   facts=['A player and coach associated with Zamalek basketball, now working in the youth sector at El Shams club. Newspapers also spelled his name «El-Ganaini», and the English spelling is not standardised.',
          "He is general supervisor of the basketball youth sector at El Shams club, per the club's official site in May 2026.",
          '17 January 2013: the Zamalek board under Mamdouh Abbas appointed him first-team coach in the staff led by Adel Abdelfattah (Zamalek Today, citing Youm7).',
          "11 October 2014: the Kuwaiti newspaper Al-Anbaa described him as Zamalek's basketball first-team coach, spelling his name «El-Ganaini».",
          'January 2015: at the 26th Dubai International Tournament Zamalek lost 103-94 to the UAE national team (Al-Bayan, 19 January 2015). The paper quoted Ali El-Ganainy, Zamalek coach and assistant to head coach Essam Abdel Hamid, saying he was unhappy with the foreign professionals and that the team missed several starters through injury or study.',
          'His date of birth, position, shirt number and height were not found in a published source.'],
   extra=[]),
 'sherif-el-sanadily': dict(
   name_en='Sherif El-Sanadily', name_ar='شريف الصناديلي',
   cat_en='Senior (men) — 1990 and 1994 World Cups, plus US college basketball (FIBA + Sports-Reference)',
   facts=['Sherif Nabil El-Sanadily is an Egyptian forward who played for Egypt at the 1990 and 1994 World Cups and spent three college seasons in the United States with UNC Wilmington.',
          'FIBA records him as Sherif Nabil A. El Sanadily, born on 19 July 1970.',
          'He was a forward and listed at 6 ft 8 in, about 203 cm, in college (Sports-Reference).',
          'He is linked with Zamalek and Gezira in the material supplied, but that link was not confirmed in a published record.',
          'At the 1990 World Cup in Argentina FIBA records eight games and 94 points at 11.8 a game, third in Egypt scoring behind Emad Mahmoud (15.1) and Ashraf El-Kordy (14.0). He was 20 at the time.',
          'His games at the 1990 World Cup: 12 points against Canada (8 August), 11 against the USSR (9 August), 8 against Argentina (10 August), 12 against Spain (13 August), 14 against Venezuela (14 August), 19 against China (15 August), 4 against Angola (17 August) and 14 against South Korea (18 August), for 94 points at 11.8.'],
   extra=[]),
 'emad-mahmoud': dict(
   name_en='Emad Mahmoud (El-Rayek)', name_ar='عماد محمود «الرايق»',
   cat_en="Senior (men) — 1988 Olympics, 1990 and 1994 World Cups, then coach of women's teams (FIBA + Olympedia)",
   facts=["Emad El-Din El-Sayed Mahmoud Ali, known as «El-Rayek», played for Ittihad of Alexandria and Egypt, then coached women's and junior teams and the Jordan women's national team.",
          'FIBA records him as Emad Mahmond and Olympedia as Emad El-Din Mahmoud Ali; born on 21 March 1966, 202 cm.',
          'He was in the Egypt team that finished 12th at the 1988 Seoul Olympics (Olympedia).',
          'At the 1990 World Cup in Argentina he played eight games at 15.1 points (FIBA), and at the 1994 World Cup in Canada six games for 33 points at 5.5 points and 1.7 rebounds (FIBA).',
          'Across the two World Cups he played 14 games and scored about 154 points.',
          'At the 1994 World Cup he scored 12 points against Greece and 13 against Argentina.',
          'His nickname «El-Rayek» appears in Akhbar El Youm; the nickname «El-Omda» was not found in any source.'],
   extra=[]),
 'ahmed-mounir': dict(
   name_en='Ahmed Mounir', name_ar='أحمد منير',
   cat_en='Senior (men) — Egypt youth and senior teams, Sporting captain, then 3x3 U21 coach (FIBA + Kooora)',
   facts=["Ahmed Mohamed Mounir Mohamed Abdelbary, known as Ahmed Mounir, is an Egyptian player tied to Sporting of Alexandria and to Egypt's youth and senior teams, who became a coach after retiring in 2021.",
          'FIBA records him as Ahmed Mohamed Monir Mohamed Abdelbary, born on 2 September 1980, 186 cm, listed as a centre in his 1999 and 2001 FIBA pages.',
          "Kooora reported on 20 June 2021 that he retired after a 26-year career. Under his captaincy Sporting won the Super League three times, the second-tier league three times and the Egyptian Cup six times, and played the Africa Champions Cup for the first time in the club's history and the Arab Championship.",
          'On 11 June 2018 Kooora reported the club renewed him for one season as first-team captain.',
          'FIBA records him at the Africa Champions Cup with Sporting in 2013 (six games at 10.8 points and 3.8 rebounds) and 2014 (seven games at 6.4 points and 3.1 rebounds).',
          'The «captain» nickname has no independent published source.'],
   extra=[]),
 'ahmed-fawzy': dict(
   name_en='Ahmed Fawzy', name_ar='أحمد فوزي',
   cat_en='Senior (men), then coach and administrator — Zamalek (archive file)',
   facts=["An archive file on Ahmed Fawzy, known as «the musician of basketball», a Zamalek man who started in Zagazig, followed his father, built a golden generation, and came back to build youth teams and lead the men's and women's sides.",
          'Born in 1973, a point guard, 5 ft 11 in as listed in old Egyptian league rosters, shirt number 4.',
          'He started in Zagazig in Sharqia in 1984 and moved to Zamalek about five years later, in 1989.',
          'His father is Captain Fawzy Radwan, a Zamalek star of the 1970s.',
          "His last documented role is head of Zamalek's women's first-team department since May 2026, after heading the club's basketball youth sector and two spells as interim and then permanent head coach of the men's first team."],
   extra=[]),
}

TITLE = {'el-sayed-abdel-hamid-mobarak': 'El-Sayed Mobarak — Egypt basketball legend',
         'abdel-rahman-hafez-ismail': "Abdel Rahman Hafez Ismail: Egypt's 1949 top scorer",
         'ahmed-sherif-fouad-aboulkheir': 'Ahmed Sherif Aboulkheir — Egypt basketball legend'}

LEDE = {'abdel-meguid-amir': 'Abdel Meguid Amir was one of the leading scorers for Egypt at the 1984 and 1988 Olympics.', 'mohamed-hamdi-osman': 'Mohamed Hamdi Osman played for Zamalek and for Egypt at the 1976 Montreal Olympics.', 'sayed-tewfik-el-sayed': 'Sayed Tewfik El-Sayed played for Gezira and for Egypt at the 1972 Munich Olympics.', 'mohamed-essam-khaled': 'Mohamed Essam Khaled played for Sporting and for Egypt at the 1972 Munich Olympics.', 'rami-ibrahim': 'Rami Ibrahim was an El Ittihad of Alexandria forward who played for Egypt at the 2014 World Championship.', 'essameldin-abou-el-nein': 'Essameldin Abou El-Nein played for El Ittihad of Alexandria and for Egypt at the 1984 Los Angeles Olympics.', 'awad-abdel-nabi': 'Awad Abdel Nabi played for Sporting and for Egypt at the 1972 and 1976 Olympics.', 'hany-moussa': 'Hany Moussa was an Al Ahly forward who played for Egypt at the 1988 Olympics and the 1994 World Championship.', 'raymond-sabounghi': 'Raymond Sabounghi played for Egypt at the 1952 Olympics and averaged 9.6 points at EuroBasket 1953.', 'ahmed-khalaf': 'Ahmed Khalaf, known as Bibo, averaged 17.0 points and 14.0 rebounds at the 2016 U17 World Cup.'}
LEDE.update({
 'amr-zahran': 'Amr Zahran is a guard who won the 2023 FIBA 3x3 Africa Cup with Egypt and the 2023 Basketball Africa League with Al Ahly.',
 'laila-khalifa': "Laila Khalifa is a shooting guard from El Zohour who came through Egypt's youth teams to the senior Women's AfroBasket.",
 'ismail-selim-mohamed': 'Ismail Selim Mohamed played for Zamalek and for Egypt at the 1972 and 1976 Olympics.',
 'farida-abdelnabi': "Farida Abdelnabi is an Al Ahly forward who has played for Egypt from under-16 level to the senior Women's AfroBasket.",
 'mohamed-ismail': 'Mohamed Ismail played at the 1988 Olympics and came back to the national team 11 years later for the 1999 AfroBasket.',
 'youssef-aboushousha': "Youssef Aboushousha came through Egypt's youth teams to play at two senior World Cups, and plays his club basketball for Ittihad of Alexandria.",
 'amr-el-gendy': "Amr El Gendy was one of Egypt's leading scorers at youth level before captaining the senior national team.",
 'patrick-gardner': 'Patrick Gardner is a 211 cm Egyptian-American centre who played for Egypt at the 2023 World Cup and the 2025 AfroBasket.',
 'tamer-moustafa': 'Tamer Moustafa is a point guard who played 12 games for Egypt at the 2009 AfroBasket.',
 'omar-samhan': "Omar Samhan is an Egyptian-American centre who starred at Saint Mary's and joined the Egyptian national team in 2011.",
})

LEDE.update({
 'meral-abdelgawad': 'Meral Abdelgawad is a 183 cm wing who was MVP of the 2016 U18 AfroBasket and went on to play college basketball in the United States.',
 'hagar-amer': 'Hagar Amer is a Sporting captain and the first Egyptian woman to win the African clubs championship three times.',
 'abdel-kader-rabieh': 'Abdel Kader Rabieh was a 205 cm centre who played for Egypt at the 1984 Los Angeles Olympics.',
 'tarek-el-sabbagh': 'Tarek El-Sabbagh played for Ittihad of Alexandria and for Egypt at the 1984 Los Angeles Olympics, and later ran the club youth sector.',
 'soraya-degheidy': "Soraya Degheidy is the first Egyptian woman to win an individual title at an African championship, and FIBA called her the Cleopatra of Egyptian basketball.",
 'adel-abdelfattah': 'Adel Abdelfattah is a Zamalek basketball name as a player, then a coach, and later a national team coach.',
 'raneem-elgedawy': 'Raneem Elgedawy is a 193 cm power forward who averaged 20.3 points and 10.0 rebounds at the 2025 AfroBasket and became the first Egyptian woman in the EuroLeague.',
 'abdel-moneim-wahby': 'Abdel Moneim Wahby founded Al Ahly basketball, refereed Olympic and World Cup finals, and became FIBA president.',
 'alain-attalah': 'Alain Attalah played for Egypt at the 1984 and 1988 Olympics and has coached in Denmark and Switzerland.',
 'ahmed-marei': 'Ahmed Marei played at the 1984 Olympics and later coached Egypt and Zamalek.',
})

LEDE.update({
 'ehab-amin': 'Ehab Amin is a guard who led the 2023 World Cup in steals and has won four Egyptian league titles and the 2023 BAL.',
 'assem-marei': 'Assem Marei is a 2.06 m centre who was among the top scorers at the 2011 U19 World Cup and has played professionally on three continents.',
 'nadine-mohamed': 'Nadine Mohamed is a 180 cm guard who was the top scorer of the 2021 Women\'s AfroBasket and is UNC Greensboro\'s all-time leading scorer.',
 'wael-badr': 'Wael Badr is a former Egypt guard with three Egyptian league titles who now coaches Zamalek.',
 'albert-fahmy-tadros': "Albert Fahmy Tadros is the only Egyptian to play at three Olympic Games, and captained Egypt to the EuroBasket 1949 title.",
 'ashraf-el-kordy': 'Ashraf El-Kordy scored 52 points in a single AfroBasket game and averaged 14.0 at the 1990 World Cup.',
 'abdel-azim-ashry': "Abdel Azim Ashry was a player, then an international referee who officiated Olympic and World Cup finals, then a basketball administrator.",
 'talaat-guenidi': 'Talaat Guenidi played for Egypt at the 1972 Munich Olympics and later coached the national team.',
 'abdel-hadi-el-gazzar': 'Abdel Hadi El-Gazzar played for Egypt at the 1984 Los Angeles Olympics.',
 'ahmed-sherif-fouad-aboulkheir': "Ahmed Sherif Fouad Aboulkheir played for Egypt at the 1972 Munich Olympics and was also one of the country's leading golfers.",
})

LEDE.update({
 'haytham-kamal': 'Haytham Kamal is a 2.08 m centre who won the Egyptian league and Cup with Ittihad of Alexandria and played at the 2014 World Cup.',
 'tamara-ibrahim': 'Tamara Ibrahim is a 184 cm Egyptian-Belgian forward who plays professionally in Belgium and for Egypt.',
 'moamen-abouelanin': 'Moamen Abouelanin is a forward who played at the 2014 World Cup and won the 2016 Africa Champions Cup with Al Ahly.',
 'omar-oraby': 'Omar Oraby is a 218 cm centre who played college basketball at USC and won the 2023 Basketball Africa League with Al Ahly.',
 'ramy-gunady': 'Ramy Gunady is a point guard who played for Egypt across three World Cups and the 2007 and 2009 AfroBaskets.',
 'medhat-youssef-mohamed': 'Medhat Youssef Mohamed played for Egypt in the golden era of 1949 and later became president of the Egyptian Basketball Federation.',
 'marwan-sarhan': 'Marwan Sarhan is a 203 cm centre who won the 2023 BAL and four Egyptian league titles with Al Ahly.',
 'youssef-abou-ouf': 'Youssef Abou Ouf played for Egypt at two Olympics and the 1950 World Cup, and later became president of the Egyptian Basketball Federation.',
 'haytham-elsaharty': 'Haytham Elsaharty spent 14 years at Zamalek and captained the club to the first Basketball Africa League title in 2021.',
 'abdel-rahman-hafez-ismail': "Abdel Rahman Hafez Ismail was Egypt's top scorer at EuroBasket 1949, where the team won gold.",
})


LEDE.update({
 'mohab-yasser': "Mohab Yasser averaged 27.6 points at the 2020 U18 AfroBasket and went on to Zamalek's first team and the senior national side.",
 'mido-taha': 'Mido Taha is a 3x3 international who played the 2022 World Cup and won gold with Egypt at the 2023 Africa Cup.',
 'abdel-nader': 'Abdel Nader is an Egyptian-American forward drafted into the NBA in 2016 who later joined the Egyptian national team.',
 'aya-elfiky': 'Aya Elfiky is an Al Ahly forward who came through every Egyptian youth team before the senior Women\'s AfroBasket.',
 'anas-mahmoud': 'Anas Mahmoud is a 214 cm centre who played college basketball at Louisville and was a 2021 BAL champion with Zamalek.',
 'armand-catafago': 'Armand Catafago played six major tournaments for Egypt in the 1940s and 1950s, including two Olympics.',
 'mostafa-meshaal': 'Mostafa Meshaal is a small forward who played 12 games for Egypt at the 2009 AfroBasket and won the 2021 BAL with Zamalek.',
 'el-sayed-abdel-hamid-mobarak': 'El-Sayed Abdel Hamid Mobarak played at the 1972 Munich Olympics and later coached Ittihad of Alexandria to Egyptian league titles.',
 'ahmed-yasser-abdelwahab': "Ahmed Yasser Abdelwahab was part of Egypt's 3x3 squad at the 2022 World Cup and the 2023 Africa Cup.",
 'hala-elshaarawy': "Hala Elshaarawy is a 184 cm forward who has played for Egypt from the 2009 U16 AfroBasket to the 2025 senior Women's AfroBasket.",
})

LEDE.update({
 'hesham-abou-serai': 'Hesham Abou Serai was Zamalek\'s playmaker and Egypt\'s number 12 at the 1994 World Cup.',
 'ahmed-adel-abdelfattah': 'Ahmed Adel Abdelfattah has been a coach, youth-sector head and board member in Zamalek basketball.',
 'ismail-ahmed-somaa': 'Ismail Ahmed, «the Egyptian Pharaoh», became the oldest player to record a triple-double in an official game.',
 'medhat-warda': 'Medhat Warda won two AfroBasket titles with Egypt and entered the FIBA Hall of Fame in 2019.',
 'ahmed-orabi': 'Ahmed Oraby, known as «Shawkat», played for Zamalek and Egypt and later ran the club\'s youth sectors.',
 'nabil-bekhit': 'Nabil Bekhit played and coached at Al Ahly and later ran its youth sectors.',
 'samir-gouda': 'Samir Gouda was a 217 cm centre who averaged 13.8 points and 8.1 rebounds for Egypt at the 1994 World Cup.',
 'ali-el-ganainy': 'Ali El-Ganainy is a Zamalek coach who now works in the El Shams youth sector.',
 'sherif-el-sanadily': 'Sherif El-Sanadily played for Egypt at the 1990 and 1994 World Cups and in the US college game.',
 'emad-mahmoud': 'Emad Mahmoud, «El-Rayek», played at the 1988 Olympics and two World Cups, then coached women\'s teams.',
 'ahmed-mounir': 'Ahmed Mounir captained Sporting of Alexandria for years and later coached Egypt\'s 3x3 under-21 side.',
 'ahmed-fawzy': 'Ahmed Fawzy, «the musician of basketball», is a Zamalek playmaker turned coach and administrator.',
})

LEDE_OLD = {'sami-mansour': 'Sami Mansour played for Egypt at the 1952 Helsinki Olympics and at EuroBasket 1953.', 'george-chalhoub': 'George Chalhoub represented Egypt at the 1952 Olympics, the 1959 World Championship and EuroBasket 1953.', 'ashraf-rabie': 'Ashraf Rabie was a Smouha forward who played for Egypt at the 2014 World Championship.', 'ashraf-sedky': 'Ashraf Sedky played for Egypt at the 1988 Seoul Olympics and the 1990 World Championship.', 'fahti-mohamed-kamel': 'Fahti Mohamed Kamel played for Zamalek and for Egypt at the 1972 and 1976 Olympics.', 'hussain-montassir': "Hussain Montassir was part of the Egypt generation that won the country's first continental title, at EuroBasket 1949.", 'sherif-genedy': 'Sherif Genedy was a Gezira guard who played for Egypt at the 2014 World Championship.', 'zaki-harari': 'Zaki Harari, known as Zouzi, captained Egypt to bronze at EuroBasket 1947.', 'kamal-kamel-mohammed': "Kamal Kamel Mohammed played for Sporting and carried Egypt's flag at the 1972 Munich Olympics.", 'robert-makzoumi': 'Robert Makzoumi played for Egypt at the 1948 London Olympics.'}

sh = clean_shell(open(SHELL, encoding='utf-8').read())
head = sh[:sh.find('<main')]
tail = sh[sh.find('</main>') + len('</main>'):]

def sources_of(ar_path):
    s = open(ar_path, encoding='utf-8').read()
    body = re.search(r"<main.*?</main>", s, re.S)
    body = body.group(0) if body else s
    m = re.search(r'<h2[^>]*>\s*المصادر\s*</h2>(.*)$', body, re.S)
    seg = m.group(1) if m else body
    out = []
    for u, t in re.findall(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', seg, re.S):
        if 'egybasketball.com' in u or re.search(r'//(wa\.me|www\.facebook\.com|facebook\.com|twitter\.com|x\.com|t\.me|api\.whatsapp\.com)/', u):
            continue
        t = html.unescape(re.sub(r'<[^>]+>', '', t)).strip() or u.split('/')[2]
        LBL = {'ويكيبيديا': 'Wikipedia', 'أولمبيديا': 'Olympedia', 'فيبا': 'FIBA', 'FIBA': 'FIBA',
               'أرشيف فيبا': 'FIBA archive', 'الاتحاد الدولي': 'FIBA', 'الأهرام': 'Al-Ahram',
               'اليوم السابع': 'Youm7', 'مصراوي': 'Masrawy', 'الوطن': 'El Watan', 'كورة بلس': 'Kora Plus',
               'يلاكورة': 'Yallakora', 'المصري اليوم': 'Al-Masry Al-Youm', 'الشروق': 'Al-Shorouk'}
        t = LBL.get(t, t)
        if re.search(r'[\u0600-\u06FF]', t):
            t = re.sub(r'^www\.', '', u.split('/')[2])
        if t not in [x[1] for x in out]:
            out.append([u, t])
    return out[:8]

def page(slug, d):
    ar_url = '%s/p/legend-%s.html' % (B, slug)
    en_slug = 'en-legend-%s.html' % slug
    url = '%s/en/p/%s' % (B, en_slug)
    name = d['name_en']
    title = TITLE.get(slug) or '%s — Egypt basketball legend | Egy Basketball' % name
    if len(title) > 60:
        title = '%s — basketball legend | Egy Basketball' % name
    desc = '%s (%s): Egyptian basketball legend — career facts and the sources behind every line.' % (name, d['name_ar'])
    desc = desc[:155]
    hd = head
    hd = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % E(title), hd, count=1)
    hd = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])', lambda m: m.group(1) + E(desc) + m.group(2), hd, count=1)
    hd = re.sub(r'(<link[^>]*rel=["\']canonical["\'][^>]*href=["\'])[^"\']*(["\'])', lambda m: m.group(1) + url + m.group(2), hd, count=1)
    if 'rel="canonical"' not in hd:
        hd = hd.replace('</head>', '<link rel="canonical" href="%s"></head>' % url, 1)
    hd = hd.replace('</head>', own_ld(url, title, desc, [('Home', 'https://egybasketball.com/en/index.html'),
        ('Legends', 'https://egybasketball.com/p/legends.html'), (name, url)], lang='en') + '</head>', 1)
    for code, u in (('ar-EG', ar_url), ('en', url), ('x-default', ar_url)):
        tag = '<link rel="alternate" hreflang="%s" href="%s">' % (code, u)
        pat = r'<link[^>]*hreflang=["\']%s["\'][^>]*>' % re.escape(code)
        hd = re.sub(pat, tag, hd, count=1) if re.search(pat, hd) else hd.replace('</head>', tag + '\n</head>', 1)
    for prop in ('og:title', 'twitter:title'):
        hd = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])' % re.escape(prop), lambda m: m.group(1) + E(title) + m.group(2), hd)
    for prop in ('og:description', 'twitter:description'):
        hd = re.sub(r'(<meta[^>]*(?:property|name)=["\']%s["\'][^>]*content=["\'])[^"\']*(["\'])' % re.escape(prop), lambda m: m.group(1) + E(desc) + m.group(2), hd)
    hd = re.sub(r'(<meta[^>]*property=["\']og:url["\'][^>]*content=["\'])[^"\']*(["\'])', lambda m: m.group(1) + url + m.group(2), hd)
    hd = re.sub(r'(<meta[^>]*property=["\']og:locale["\'][^>]*content=["\'])[^"\']*(["\'])', lambda m: m.group(1) + 'en_US' + m.group(2), hd)
    hd = re.sub(r"<style>\.post-title\{[^}]*\}</style>\n?", "", hd)
    hd = hd.replace('</head>', "<style>.post-title{display:block!important;float:none!important;clear:both!important;width:100%!important;font-size:1.45em;margin:0 0 14px;font-weight:700;line-height:1.5}table.sup th,table.sup td{padding:7px 14px!important;vertical-align:top;text-align:left}table.sup th:first-child,table.sup td:first-child{white-space:nowrap;width:1%}</style>\n</head>", 1)

    rows = [('Name (English)', name), ('Name (Arabic)', d['name_ar']), ('Category and evidence', d['cat_en'])]
    tbl = "<table class='sup'><thead><tr><th>Item</th><th>Detail</th></tr></thead><tbody>" + ''.join(
        "<tr><td>%s</td><td>%s</td></tr>" % (E(k), E(v)) for k, v in rows) + "</tbody></table>"
    facts = ''.join('<li>%s</li>' % E(f) for f in d['facts'])
    srcs = sources_of(os.path.join(ROOT, 'p', 'legend-%s.html' % slug))
    src_html = ''.join("<li><a href='%s' rel='noopener nofollow'>%s</a></li>" % (E(u), E(t)) for u, t in srcs) or '<li>No external sources recorded on the Arabic page.</li>'
    body = ("<main class='centered-bottom' id='main' role='main' tabindex='-1'>"
            "<h1 class='post-title entry-title'>%s</h1>"
            "<div class='post-body entry-content float-container'><div class='nw'>" % E(name)
            + "<p>%s</p>" % E((LEDE_OLD | LEDE).get(slug, '%s is recorded in the Egy Basketball archive of Egyptian basketball legends.' % name))
            + "<h2>Player card</h2>" + tbl
            + "<h2>Key facts</h2><ul>%s</ul>" % facts
            + "<h2>Sources</h2><ul>%s</ul>" % src_html
            + "<p class='src'><a href='%s'>النسخة العربية</a> · Arabic version of this page · <a href='https://egybasketball.com/p/legends.html'>All Egyptian basketball legends</a></p>" % ar_url
            + "</div></div></main>")
    open(os.path.join(ROOT, 'en/p', en_slug), 'w', encoding='utf-8').write(hd + body + tail)
    return en_slug

made = []
for slug in (SLUGS or list(TR)):
    if slug not in TR:
        print('NO TRANSLATION', slug); continue
    if not os.path.exists(os.path.join(ROOT, 'p', 'legend-%s.html' % slug)):
        print('NO AR PAGE', slug); continue
    made.append(page(slug, TR[slug]))
print('written', len(made))
for m in made: print(m)
