import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Fix login-footer CSS to explicitly center it when absolute
footer_css_old = '''    #login-footer {
      width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10; padding-bottom: 20px;
    }
    @media (min-width: 769px) {
      #login-footer { position: absolute; bottom: 0px; }
    }'''

footer_css_new = '''    #login-footer {
      width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10; padding-bottom: 20px;
    }
    @media (min-width: 769px) {
      #login-footer { position: absolute; bottom: 0px; left: 0; right: 0; }
    }'''

text = text.replace(footer_css_old, footer_css_new)

# Fix login-box inline margin: auto
text = text.replace('overflow: hidden; margin: auto; flex-shrink: 0;"', 'overflow: hidden; flex-shrink: 0;"')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
