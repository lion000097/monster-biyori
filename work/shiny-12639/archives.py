"""Apply the project's current-plus-five Pages retention to this release."""
import json
import re

def rotate(repo,out):
    config=(repo/'_config.yml').read_text()
    archive=(out/'archive.html').read_text()
    fallback=(repo/'404.html').read_text()
    m=re.search(r'^const historical=(\{[^\n]+\});$',fallback,re.M)
    entries=json.loads(m[1])
    for patch in range(21,29):
        v=f'1.26.{patch}';prefix='releases/'+v+'/'
        link=f'https://github.com/lion000097/monster-biyori/releases/download/v{v}/monster-biyori-{v}.zip'
        assert archive.count('href="'+link+'"')==1
        browser_link=' ・ <a href="'+prefix+'game.html">ブラウザで開く</a>'
        assert archive.count(browser_link)==1;archive=archive.replace(browser_link,'')
        for file in ('game.html','launcher-game.html'):
            p=prefix+file
            assert '"'+p+'"' not in config and p not in entries
            config+='  - "'+p+'"\n';entries[p]=[v,link,'Ver. '+v+' のZIP']
    history=json.dumps(entries,ensure_ascii=False,separators=(',',':'))
    (out/'404.html').write_text(fallback[:m.start(1)]+history+fallback[m.end(1):])
    (out/'_config.yml').write_text(config)
    (out/'archive.html').write_text(archive)
