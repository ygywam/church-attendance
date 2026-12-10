import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace lunar-javascript with korean-lunar-calendar
content = content.replace('<script src="https://cdn.jsdelivr.net/npm/lunar-javascript/lunar.js"></script>', '<script src="https://cdn.jsdelivr.net/npm/korean-lunar-calendar/dist/korean-lunar-calendar.min.js"></script>')

# Re-add calendarConverter instantiation right before monthBdays
content = content.replace('let monthBdays = [];', 'const calendarConverter = new KoreanLunarCalendar();\n      let monthBdays = [];')

old_convert_block = '''              let lunarDate = Lunar.fromYmd(y, bMonth, bDay);
              let solarDate = lunarDate.getSolar();
              if (solarDate.getYear() === bdayYear && solarDate.getMonth() === bdayMonth) {
                monthBdays.push({
                  dateNum: solarDate.getDay(),'''

new_convert_block = '''              calendarConverter.setLunarDate(y, bMonth, bDay, false);
              let solarDate = calendarConverter.getSolarCalendar();
              if (solarDate.year === bdayYear && solarDate.month === bdayMonth) {
                monthBdays.push({
                  dateNum: solarDate.day,'''

content = content.replace(old_convert_block, new_convert_block)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
