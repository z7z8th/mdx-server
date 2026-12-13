import sys
import re
from file_util import *
from mdict_query import IndexBuilder

def get_definition_mdx(word, builder, res_dir, with_title=True):
    """根据关键字得到MDX词典的解释"""
    content = builder.mdx_lookup(word)
    if len(content) < 1:
        try:
            from pattern.en import lemma
            word = lemma(word)
            print("lemma: " + word)
            content = builder.mdx_lookup(word)
        except:
            pass

    if len(content) < 1:
        return ''
    rst = re.match(r"@@@LINK=([\w\s]+)", content[0])
    if rst:
        link = rst[1].strip()
        content = builder.mdx_lookup(link)
    str_content = ""
    if len(content) > 0:
        for c in content:
            str_content += c.replace("\r\n","").replace("entry:/","")

    injection = []
    injection_html = ''
    output_html = ''

    file_util_get_files(res_dir, injection)

    for p in injection:
        if file_util_is_ext(p, 'html'):
            injection_html += file_util_read_text(p)

    #return [bytes(str_content, encoding='utf-8')]
    title = ''
    output_html = str_content + injection_html
    if with_title:
        title = f"<div style='border: 1px solid #ccc; border-radius: 8px; padding-left: 0.5rem; margin-top: 1rem;'>{word} | {builder._title}</div>"
    if output_html:
        return title + output_html
    else:
        return ''

def get_definition_mdd(word, builder: IndexBuilder):
    """根据关键字得到MDX词典的媒体"""
    word = word.replace("/","\\")
    content = builder.mdd_lookup(word)
    if len(content) > 0:
        return content[0]
    else:
        return 
