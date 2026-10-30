import re
import json
import os

def fix_url(u):
    if not u or not isinstance(u, str):
        return ''
    u = u.strip()
    if 'photo-request' in u or 'placeholder' in u:
        return ''
    if u.startswith('//'):
        return 'https:' + u
    if u.startswith('/'):
        return 'https://img3.shaadi.com' + u
    return u

def patch_suite_portal():
    path = 'src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Suite_Portal.html'
    if not os.path.exists(path):
        return
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update waLeadsData in script
    m_leads = re.search(r'(<script id="waLeadsData" type="application/json">)(.*?)(</script>)', html, re.DOTALL)
    if m_leads:
        leads = json.loads(m_leads.group(2))
        for l in leads:
            if 'photo' in l:
                l['photo'] = fix_url(l['photo'])
        html = html[:m_leads.start(2)] + json.dumps(leads, indent=2) + html[m_leads.end(2):]
        print('Updated waLeadsData in Shaadi_Suite_Portal.html')

    # 2. Fix POOL_CANDIDATES
    m_pool = re.search(r'const POOL_CANDIDATES = (\[.*?\]);\n', html)
    if m_pool:
        pool = json.loads(m_pool.group(1))
        for c in pool:
            if 'photo_url' in c:
                c['photo_url'] = fix_url(c['photo_url'])
        html = html[:m_pool.start(1)] + json.dumps(pool) + html[m_pool.end(1):]
        print('Updated POOL_CANDIDATES in Shaadi_Suite_Portal.html')

    # 3. Fix MASTER_RECORDS
    m_master = re.search(r'const MASTER_RECORDS = (\[.*?\]);\n', html)
    if m_master:
        master = json.loads(m_master.group(1))
        for r in master:
            if 'Photo_Thumbnail' in r:
                r['Photo_Thumbnail'] = fix_url(r['Photo_Thumbnail'])
            if 'Photo_List' in r and isinstance(r['Photo_List'], list):
                r['Photo_List'] = [fix_url(p) for p in r['Photo_List'] if fix_url(p)]
        html = html[:m_master.start(1)] + json.dumps(master) + html[m_master.end(1):]
        print('Updated MASTER_RECORDS in Shaadi_Suite_Portal.html')

    # 4. Fix WARM_LEADS
    m_warm = re.search(r'const WARM_LEADS = (\{.*?\});\n', html)
    if m_warm:
        warm = json.loads(m_warm.group(1))
        for k, v in warm.items():
            if 'photo_url' in v:
                v['photo_url'] = fix_url(v['photo_url'])
        html = html[:m_warm.start(1)] + json.dumps(warm) + html[m_warm.end(1):]
        print('Updated WARM_LEADS in Shaadi_Suite_Portal.html')

    # 5. Ensure meta referrer
    if '<meta name="referrer"' not in html:
        html = html.replace('<head>', '<head>\n  <meta name="referrer" content="no-referrer">')
        print('Added meta referrer')

    # 6. Define global fallbackUrl and formatPhoto
    helper_code = '''
    window.fallbackUrl = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 150' width='100%' height='100%'><rect width='100%' height='100%' fill='%231e293b'/><circle cx='60' cy='52' r='26' fill='%23475569'/><path d='M20 135 c0 -32 20 -48 40 -48 s40 16 40 48' fill='%23475569'/><text x='50%' y='85%' font-family='sans-serif' font-size='10' font-weight='600' fill='%2394a3b8' text-anchor='middle'>Photo Protected</text></svg>";

    window.formatPhoto = function(url) {
      if (!url || typeof url !== 'string') return window.fallbackUrl;
      url = url.trim();
      if (url === '' || url.includes('placeholder') || url.includes('photo-request')) return window.fallbackUrl;
      if (url.startsWith('//')) return 'https:' + url;
      if (url.startsWith('/')) return 'https://img3.shaadi.com' + url;
      return url;
    };
'''
    if 'window.formatPhoto' not in html:
        html = re.sub(r'(<script>\s*let WA_LEADS)', helper_code + r'\n\1', html)
        print('Injected helper_code')

    # 7. Update img tags in renderDossier
    html = re.sub(
        r'<img\s+src="\$\{photoSrc\}"[^>]*class="([^"]*)"[^>]*>',
        r'<img src="${window.formatPhoto(photoSrc)}" alt="${lead.name}" referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=window.fallbackUrl;" class="\1">',
        html
    )

    # 8. Update img tags in renderWaCards
    html = re.sub(
        r'<img\s+src="\$\{photo\}"[^>]*class="w-14\s+h-18([^"]*)"[^>]*>',
        r'<img src="${window.formatPhoto(photo)}" referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=window.fallbackUrl;" class="w-14 h-18\1">',
        html
    )

    # 9. Update img tags in renderPoolCards
    html = re.sub(
        r'<img\s+src="\$\{photo\}"[^>]*class="w-16\s+h-20([^"]*)"[^>]*>',
        r'<img src="${window.formatPhoto(photo)}" referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=window.fallbackUrl;" class="w-16 h-20\1">',
        html
    )

    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('Shaadi_Suite_Portal.html patched successfully!')

def patch_180_review():
    path = 'src/apps/shaadi-profile-toolkit/dashboard/Shaadi_180_Elite_33_Gunas_Review.html'
    if not os.path.exists(path):
        return
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<meta name="referrer"' not in html:
        html = html.replace('<head>', '<head>\n  <meta name="referrer" content="no-referrer">')

    # Inject fallbackUrl
    fallback_def = 'window.fallbackUrl = "data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 120 150\' width=\'100%\' height=\'100%\'><rect width=\'100%\' height=\'100%\' fill=\'%231e293b\'/><circle cx=\'60\' cy=\'52\' r=\'26\' fill=\'%23475569\'/><path d=\'M20 135 c0 -32 20 -48 40 -48 s40 16 40 48\' fill=\'%23475569\'/><text x=\'50%\' y=\'85%\' font-family=\'sans-serif\' font-size=\'10\' font-weight=\'600\' fill=\'%2394a3b8\' text-anchor=\'middle\'>Photo Protected</text></svg>";'
    if 'window.fallbackUrl' not in html:
        html = re.sub(r'(<script>)', r'\1\n    ' + fallback_def, html, count=1)

    # Clean photo-request in dataset
    html = re.sub(r'https?://img3\.shaadi\.com/imgs/profiles/\w+-photo-request-\w+\.gif', '', html)

    # Add referrerpolicy and onerror to img tags
    html = re.sub(
        r'<img\s+([^>]*?)class="([^"]*card-photo[^"]*)"([^>]*)>',
        r'<img \1 referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=window.fallbackUrl;" class="\2" \3>',
        html
    )

    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('Shaadi_180_Elite_33_Gunas_Review.html patched successfully!')

if __name__ == '__main__':
    patch_suite_portal()
    patch_180_review()
