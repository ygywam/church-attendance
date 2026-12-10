import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Replace all 2024 with 2026 inside the devlog area ONLY
idx1 = text.find('<div id="sec-devlog"')
idx2 = text.find('</div>\n\n    </main>', idx1)

if idx1 != -1 and idx2 != -1:
    devlog_text = text[idx1:idx2]
    # Simple replace since the only '2024's in there are the dates
    devlog_text_updated = devlog_text.replace('2024-', '2026-').replace('2024.11', '2026.11').replace('2024.10', '2026.10')
    
    text = text[:idx1] + devlog_text_updated + text[idx2:]
    print("YEARS REPLACED")
else:
    print("DEVLOG AREA NOT FOUND")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
