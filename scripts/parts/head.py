def get_head():
    return """<!DOCTYPE html>
<html lang="en" class="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Executive Partner Search Intelligence & Analytics • Shaadi.com Enterprise</title>
  
  <!-- Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
  
  <!-- Tailwind CSS CDN -->
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      darkMode: 'class',
      theme: {
        extend: {
          fontFamily: {
            sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
            display: ['"Plus Jakarta Sans"', 'Inter', 'sans-serif'],
            mono: ['"JetBrains Mono"', 'monospace'],
          },
          colors: {
            executive: {
              navy: '#050811',
              card: '#0a0f1d',
              cardBorder: '#1e293b',
              surface: '#0f172a',
              surfaceHover: '#16213b',
              accentCyan: '#06b6d4',
              accentIndigo: '#6366f1',
              accentRose: '#f43f5e',
              accentEmerald: '#10b981',
              accentGold: '#f59e0b',
            }
          }
        }
      }
    }
  </script>

  <!-- Chart.js & SheetJS -->
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js"></script>

  <style>
    /* Custom Scrollbars */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, 0.25); border-radius: 9999px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(148, 163, 184, 0.45); }

    /* Glassmorphism & Enterprise UI */
    .glass-card {
      background: rgba(10, 15, 29, 0.88);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid rgba(255, 255, 255, 0.08);
      transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .glass-card:hover {
      border-color: rgba(255, 255, 255, 0.15);
    }
    
    .light .glass-card {
      background: rgba(255, 255, 255, 0.95);
      border: 1px solid rgba(226, 232, 240, 0.9);
      box-shadow: 0 4px 18px -2px rgba(0, 0, 0, 0.05);
    }
    .light .glass-card:hover {
      border-color: rgba(203, 213, 225, 1);
      box-shadow: 0 6px 24px -2px rgba(0, 0, 0, 0.08);
    }

    /* Light Mode Overrides */
    .light {
      background-color: #f8fafc !important;
      color: #0f172a !important;
    }
    .light .text-slate-100 { color: #0f172a !important; }
    .light .text-slate-200 { color: #1e293b !important; }
    .light .text-slate-300 { color: #334155 !important; }
    .light .text-slate-400 { color: #64748b !important; }
    .light .bg-[#050811] { background-color: #f8fafc !important; }
    .light .bg-[#0a0f1d] { background-color: #ffffff !important; }
    .light .bg-[#0f172a] { background-color: #f1f5f9 !important; }
    .light .border-slate-800 { border-color: #e2e8f0 !important; }
    .light .border-white\/10 { border-color: #e2e8f0 !important; }

    /* Tooltip styling */
    .tooltip-box {
      visibility: hidden;
      opacity: 0;
      transition: opacity 0.2s;
    }
    .has-tooltip:hover .tooltip-box {
      visibility: visible;
      opacity: 1;
    }

    /* Print styling */
    @media print {
      body { background: white !important; color: black !important; }
      .no-print { display: none !important; }
      .glass-card { border: 1px solid #ccc !important; box-shadow: none !important; }
    }
  </style>
</head>
<body class="bg-[#050811] text-slate-100 min-h-screen font-sans selection:bg-emerald-500 selection:text-white transition-colors duration-200">
"""
