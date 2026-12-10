import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('<script src="https://cdn.jsdelivr.net/npm/korean-lunar-calendar/dist/korean-lunar-calendar.min.js"></script>', '<script src="https://cdn.jsdelivr.net/npm/lunar-javascript/lunar.js"></script>')

content = content.replace('const calendarConverter = new KoreanLunarCalendar();', '')

old_val_check = '''          let val = String(m[lunarCol]).trim().toUpperCase();
          if (val === "O" || val === "0" || val.includes("음") || val === "YES" || val === "Y" || val === "TRUE") isLunar = true;'''
new_val_check = '''          let val = String(m[lunarCol]).trim();
          if (val !== "") isLunar = true;'''
content = content.replace(old_val_check, new_val_check)

old_convert_block = '''              calendarConverter.setLunarDate(y, bMonth, bDay, false); 
              if (calendarConverter.solarYear === bdayYear && calendarConverter.solarMonth === bdayMonth) {
                monthBdays.push({
                  dateNum: calendarConverter.solarDay,'''

new_convert_block = '''              let lunarDate = Lunar.fromYmd(y, bMonth, bDay);
              let solarDate = lunarDate.getSolar();
              if (solarDate.getYear() === bdayYear && solarDate.getMonth() === bdayMonth) {
                monthBdays.push({
                  dateNum: solarDate.getDay(),'''

content = content.replace(old_convert_block, new_convert_block)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
