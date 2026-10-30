import re

for filepath in [
    'src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Suite_Portal.html',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Suite_Portal.html'
]:
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Remove the misplaced text between </script> and <script>
    misplaced_pattern = r'\]</script>\s*window\.fallbackUrl =.*?(?=<\s*script\s*>)'
    if re.search(misplaced_pattern, html, re.DOTALL):
        html = re.sub(misplaced_pattern, ']</script>\n  ', html, flags=re.DOTALL)
        print(f'Removed misplaced script text from {filepath}')

    # 2. Inject helper script inside <head>
    head_helper = '''  <script>
    window.fallbackUrl = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 150' width='100%' height='100%'><rect width='100%' height='100%' fill='%231e293b'/><circle cx='60' cy='52' r='26' fill='%23475569'/><path d='M20 135 c0 -32 20 -48 40 -48 s40 16 40 48' fill='%23475569'/><text x='50%' y='85%' font-family='sans-serif' font-size='10' font-weight='600' fill='%2394a3b8' text-anchor='middle'>Photo Protected</text></svg>";

    window.formatPhoto = function(url) {
      if (!url || typeof url !== 'string') return window.fallbackUrl;
      url = url.trim();
      if (url === '' || url.includes('placeholder') || url.includes('photo-request')) return window.fallbackUrl;
      if (url.startsWith('//')) return 'https:' + url;
      if (url.startsWith('/')) return 'https://img3.shaadi.com' + url;
      return url;
    };
  </script>'''

    # Remove any existing head_helper if duplicate
    html = re.sub(r'<script>\s*window\.fallbackUrl = .*?window\.formatPhoto = .*?</script>\s*', '', html, flags=re.DOTALL)

    # Insert right before </head>
    html = html.replace('</head>', head_helper + '\n</head>')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'Successfully updated {filepath}')

