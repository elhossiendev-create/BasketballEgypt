# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,'/tmp/central')
from news_en_auto import build
def lk(h,t): return f'<a href="../../p/{h}">{t}</a>'
b=[]
b.append('<p>Cairo Basketball Region has announced important amendments to the Cairo minis (baram) schedules for the U13, U12 and U10 competitions on Friday 4 and Saturday 5 December 2026. All time and venue changes as per the updated schedules are listed below.</p>')
b.append('<h3>U13 Boys - Saturday 5 December ('+lk('matches-u13-boys.html','Full schedule')+')</h3><ul>')
b+=['<li>Gezira x Sporting El Katameya: 4:00 PM at Misr Petroleum hall (was 6:00 PM at Degla El Nakheel).</li>',
 '<li>El Shomarekha x Tagan: 6:00 PM at Degla El Nakheel (was Telecom Egypt x El Shomarekha 4:00 PM).</li>',
 '<li>Telecom Egypt x Degla Maadi: 4:00 PM at Sheraton (was Tagan x Degla Maadi 6:00 PM at Degla El Nakheel).</li>',
 '<li>El Tayaran x Zed: 6:00 PM instead of 4:00 PM (El Sekka El Hadid).</li>',
 '<li>El Sekka El Hadid x Green Hills: 8:00 PM instead of 6:00 PM.</li>',
 '<li>Petrojet x Rebound: at El Sekka El Hadid instead of Sheraton (4:00 PM).</li>']
b.append('</ul>')
b.append('<h3>U13 Girls - Saturday 5 December ('+lk('matches-u13-girls.html','Full schedule')+')</h3><ul>')
b+=['<li>Gezira (B) x Degla Lotus: 6:00 PM instead of 8:00 PM.</li>',
 '<li>El Sekka El Hadid x El Kahraba: 8:00 PM instead of 6:00 PM.</li>',
 '<li>The El Nasr hall group moved to Zohour (Tagamoa) hall: Zohour Tagamoa x El Nasr 8:00 PM, Cairo x Sporting El Katameya 6:00 PM, El Ghaba x Talaee El Geish 4:00 PM.</li>',
 '<li>Gezira Youth Center x Rebound: 6:00 PM at Gezira Youth Center (was El Tayaran x Rebound at Sheraton).</li>',
 '<li>Zohour (B) x Sheraton: 8:00 PM at Gezira Youth Center.</li>',
 '<li>City Club Beni Suef x Green Hills (B): 4:00 PM at Gezira Youth Center (was 8:00 PM at Sheraton).</li>',
 '<li>El Tayaran x Heliopolis El Shorouk: 4:00 PM at El Shams (was Gezira Youth Center x Heliopolis El Shorouk).</li>',
 '<li>El Shams x Degla El Nakheel: 6:00 PM (was El Shams x Manshiyet El Tahrir).</li>',
 '<li>Nasr City x Manshiyet El Tahrir: 8:00 PM (was Nasr City x Degla El Nakheel).</li>']
b.append('</ul>')
b.append('<h3>U12 Girls - Friday 4 December ('+lk('matches-u12-girls.html','Full schedule')+')</h3><ul>')
b+=['<li>Zed x Sporting El Katameya: 5:00 PM instead of 3:30 PM (Platinum).</li>',
 '<li>Moved from Tagamoa Heights to Green Hills: Degla Lotus x Maadi 3:30 PM, Mokattam x El Nasr 5:00 PM, Petrosport x El Tamin 6:30 PM.</li>',
 '<li>Sheraton x YMCA: 8:00 PM at Green Hills (was 3:30 PM at Sheraton).</li>',
 '<li>Moved to Nasr City hall: Green Hills (A) x Rebound 5:00 PM, Green Hills (B) x Code 6:30 PM, City Club Banha x Shorouk (B) 8:00 PM, El Shams x El Ghaba 6:30 PM.</li>',
 '<li>Nasr City x Zohour (Tagamoa): 5:00 PM at Nasr City (was Zohour Tagamoa x Heliopolis Shorouk A at Green Hills 3:30 PM).</li>',
 '<li>Degla Maadi x Heliopolis Shorouk (A): 3:30 PM at Nasr City (was Madinaty x Degla Maadi at Sheraton 5:00 PM).</li>',
 '<li>Madinaty x Royal: 8:00 PM at Tagamoa Heights (was Royal x Nasr City at Nasr City 5:00 PM).</li>']
b.append('</ul>')
b.append('<h3>U12 Boys - Friday 4 December ('+lk('matches-u12-boys.html','Full schedule')+')</h3><ul>')
b+=['<li>El Shams x Degla El Nakheel: 5:00 PM instead of 3:30 PM.</li>',
 '<li>El Nasr x Heliopolis El Shorouk: 3:30 PM instead of 5:00 PM.</li>']
b.append('</ul>')
b.append('<h3>U10 Girls (3x3) - Friday 4 December ('+lk('c-u10-girls.html','Full schedule')+')</h3><ul>')
b+=['<li>Heliopolis x El Kahraba: 9:30 AM at Zohour (was Heliopolis x Zed).</li>',
 '<li>Games are distributed over courts 1, 2 and 3 as per the updated schedule.</li>']
b.append('</ul>')
b.append('<p>The Region urged all teams to check the new times carefully. The amended U13 boys schedule did not mention the Zohour (Tagamoa) and El Obour fixtures; we will update once an official clarification is issued.</p>')
b.append('<p>#EgyBasketball #EgyptianBasketball #CairoRegion #Minis #ScheduleUpdate</p>')
build('en-news-minis-schedule-update-2026-12-02',
 'Important amendments to Cairo minis schedules: new times and venues for U13, U12 and U10',
 'Cairo Region announced important changes to the minis schedules on 4-5 December 2026: times, venues and some pairings changed across U13, U12 and U10 competitions.',
 '\n'.join(b),'minis-schedule-update-2026-12-02')
print('EN built')
