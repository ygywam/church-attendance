import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

mobile_form_css = '''
    /* Mobile Form Layout Fix */
    @media (max-width: 768px) {
      .flex-row { flex-wrap: wrap !important; gap: 12px !important; margin-bottom: 15px !important; }
      .flex-col { flex: 1 1 calc(50% - 12px) !important; min-width: 140px !important; margin: 0 !important; }
      .flex-col label { 
        font-size: 13px !important; 
        margin-bottom: 6px !important; 
        display: block !important; 
        word-break: keep-all !important;
        white-space: nowrap !important;
      }
      .flex-col select, .flex-col input { 
        padding: 10px !important; 
        font-size: 15px !important; 
        width: 100% !important;
        box-sizing: border-box !important;
      }
    }
'''

idx = text.rfind('</style>')
if idx != -1:
    text = text[:idx] + mobile_form_css + text[idx:]
    with codecs.open('index.html', 'w', 'utf-8') as f:
        f.write(text)
    print("CSS INJECTED")
else:
    print("NOT FOUND")
