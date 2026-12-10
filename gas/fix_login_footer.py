import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Remove inline positioning from login-footer
text = text.replace('<div id="login-footer" style="position: relative; margin-top: 20px; width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10; flex-shrink: 0;">',
                    '<div id="login-footer">')
text = text.replace('<div id="login-footer" style="position: absolute; bottom: 15px; left: 0; width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10;">',
                    '<div id="login-footer">')

# Add CSS rules for #login-footer
footer_css = '''
    #login-footer {
      width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10; padding-bottom: 20px;
    }
    @media (min-width: 769px) {
      #login-footer { position: absolute; bottom: 0px; }
    }
    @media (max-width: 768px) {
      #login-footer { position: relative; margin-top: 20px; flex-shrink: 0; }
    }
'''
if '#login-footer {' not in text:
    text = text.replace('</style>', footer_css + '\n  </style>')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
