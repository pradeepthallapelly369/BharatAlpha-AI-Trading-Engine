import json

with open("src/apps/shaadi-profile-toolkit/data/curated_batch_200_high_eq.json") as f:
    profiles = json.load(f)

html = """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Curated 200 High-EQ Profiles - Shaadi Intelligence Suite</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
</head>
<body class="bg-gray-900 text-gray-100 min-h-screen font-sans">
    <div class="max-w-7xl mx-auto px-4 py-8">
        <header class="flex flex-col md:flex-row justify-between items-center mb-8 bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-xl">
            <div>
                <h1 class="text-3xl font-bold text-pink-400 flex items-center gap-3">
                    <i class="fa-solid fa-heart-circle-check"></i> Curated 200 High-EQ Roster (Salary >20L • Goud/CNB • Never Married)
                </h1>
                <p class="text-gray-400 mt-2">Optimized for 10-15 second rapid pacing (Batches of 25). Target completion by 12:00 AM.</p>
            </div>
            <div class="mt-4 md:mt-0 flex gap-4">
                <div class="bg-gray-900 px-4 py-2 rounded-lg border border-gray-700 text-center">
                    <span class="block text-2xl font-bold text-green-400" id="completed-count">0</span>
                    <span class="text-xs text-gray-400">Dispatched Today</span>
                </div>
                <div class="bg-gray-900 px-4 py-2 rounded-lg border border-gray-700 text-center">
                    <span class="block text-2xl font-bold text-pink-400">200</span>
                    <span class="text-xs text-gray-400">Total Curated</span>
                </div>
            </div>
        </header>

        <!-- Batch Controls & Search -->
        <div class="bg-gray-800 p-4 rounded-xl border border-gray-700 mb-6 flex flex-wrap gap-4 items-center justify-between">
            <div class="flex flex-wrap gap-2 items-center">
                <span class="text-sm font-semibold text-gray-300">Select Batch:</span>
                <button onclick="filterBatch('all')" class="batch-btn px-3 py-1 bg-pink-600 text-white rounded-lg text-sm font-medium hover:bg-pink-700 transition active">All (200)</button>
                <button onclick="filterBatch(1)" class="batch-btn px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm font-medium hover:bg-gray-600 transition">Batch 1 (1-25)</button>
                <button onclick="filterBatch(2)" class="batch-btn px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm font-medium hover:bg-gray-600 transition">Batch 2 (26-50)</button>
                <button onclick="filterBatch(3)" class="batch-btn px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm font-medium hover:bg-gray-600 transition">Batch 3 (51-75)</button>
                <button onclick="filterBatch(4)" class="batch-btn px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm font-medium hover:bg-gray-600 transition">Batch 4 (76-100)</button>
                <button onclick="filterBatch(5)" class="batch-btn px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm font-medium hover:bg-gray-600 transition">Batch 5 (101-125)</button>
                <button onclick="filterBatch(6)" class="batch-btn px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm font-medium hover:bg-gray-600 transition">Batch 6 (126-150)</button>
                <button onclick="filterBatch(7)" class="batch-btn px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm font-medium hover:bg-gray-600 transition">Batch 7 (151-175)</button>
                <button onclick="filterBatch(8)" class="batch-btn px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm font-medium hover:bg-gray-600 transition">Batch 8 (176-200)</button>
            </div>
            <div>
                <input type="text" id="search-input" placeholder="Search name, city, caste..." onkeyup="searchProfiles()" class="px-4 py-2 bg-gray-900 border border-gray-700 rounded-lg text-sm text-white focus:outline-none focus:border-pink-500 w-64">
            </div>
        </div>

        <!-- Profiles Grid -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" id="profile-grid">
"""

for i, p in enumerate(profiles):
    batch_num = (i // 25) + 1
    msg = p.get("high_eq_outreach_message", "").replace('"', '\\"')
    html += f"""
            <div class="profile-card bg-gray-800 rounded-xl border border-gray-700 overflow-hidden shadow-lg flex flex-col justify-between" data-batch="{batch_num}" data-name="{p.get("name","").lower()}" data-city="{p.get("city","").lower()}" data-caste="{p.get("caste","").lower()}">
                <div class="p-5">
                    <div class="flex justify-between items-start mb-3">
                        <div>
                            <span class="text-xs font-bold uppercase tracking-wider px-2 py-1 bg-pink-900 text-pink-300 rounded">Batch {batch_num} • #{i+1}</span>
                            <h2 class="text-xl font-bold text-white mt-2">{p.get("name")} <span class="text-sm font-normal text-gray-400">({p.get("age")} yrs)</span></h2>
                        </div>
                        <div class="text-right">
                            <span class="text-xs font-semibold text-green-400 bg-green-900 px-2 py-1 rounded">Score: {p.get("pattern_score")}</span>
                        </div>
                    </div>
                    <div class="space-y-1 text-sm text-gray-300 mb-4">
                        <p><i class="fa-solid fa-briefcase w-5 text-pink-400"></i> {p.get("occupation")}</p>
                        <p><i class="fa-solid fa-graduation-cap w-5 text-pink-400"></i> {p.get("education")}</p>
                        <p><i class="fa-solid fa-indian-rupee-sign w-5 text-pink-400"></i> <strong class="text-white">{p.get("income_str")}</strong></p>
                        <p><i class="fa-solid fa-location-dot w-5 text-pink-400"></i> {p.get("city")} • {p.get("caste")}</p>
                        <p><i class="fa-solid fa-user-shield w-5 text-pink-400"></i> {p.get("managed_by")}</p>
                    </div>
                    <div class="bg-gray-900 p-3 rounded-lg border border-gray-700 mb-4 text-xs text-gray-300">
                        <p class="font-semibold text-pink-300 mb-1"><i class="fa-solid fa-comment-dots"></i> High-EQ Outreach Message:</p>
                        <p class="italic message-text">{p.get("high_eq_outreach_message")}</p>
                    </div>
                </div>
                <div class="p-4 bg-gray-900 border-t border-gray-700 flex items-center justify-between gap-3">
                    <button onclick="copyMessage(this, `{msg}`)" class="flex-1 px-3 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-xs font-semibold transition flex items-center justify-center gap-2">
                        <i class="fa-solid fa-copy"></i> Copy Msg
                    </button>
                    <a href="{p.get("profile_url")}" target="_blank" onclick="markDispatched(this)" class="flex-1 px-3 py-2 bg-pink-600 hover:bg-pink-700 text-white rounded-lg text-xs font-semibold transition flex items-center justify-center gap-2 text-center">
                        <i class="fa-solid fa-external-link-alt"></i> Open Profile
                    </a>
                </div>
            ></div>
    """

html += """
        </div>
    </div>

    <script>
        let completedCount = 0;

        function filterBatch(batchNum) {
            document.querySelectorAll(".batch-btn").forEach(btn => {
                btn.classList.remove("bg-pink-600", "text-white");
                btn.classList.add("bg-gray-700", "text-gray-300");
            });
            event.target.classList.remove("bg-gray-700", "text-gray-300");
            event.target.classList.add("bg-pink-600", "text-white");

            const cards = document.querySelectorAll(".profile-card");
            cards.forEach(card => {
                if (batchNum === "all" || card.dataset.batch == batchNum) {
                    card.style.display = "flex";
                } else {
                    card.style.display = "none";
                }
            });
        }

        function searchProfiles() {
            const query = document.getElementById("search-input").value.toLowerCase();
            const cards = document.querySelectorAll(".profile-card");
            cards.forEach(card => {
                const name = card.dataset.name;
                const city = card.dataset.city;
                const caste = card.dataset.caste;
                if (name.includes(query) || city.includes(query) || caste.includes(query)) {
                    card.style.display = "flex";
                } else {
                    card.style.display = "none";
                }
            });
        }

        function copyMessage(btn, text) {
            navigator.clipboard.writeText(text).then(() => {
                const original = btn.innerHTML;
                btn.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
                btn.classList.remove("bg-indigo-600", "hover:bg-indigo-700");
                btn.classList.add("bg-green-600");
                setTimeout(() => {
                    btn.innerHTML = original;
                    btn.classList.remove("bg-green-600");
                    btn.classList.add("bg-indigo-600", "hover:bg-indigo-700");
                }, 2000);
            });
        }

        function markDispatched(link) {
            const card = link.closest(".profile-card");
            if (!card.classList.contains("dispatched")) {
                card.classList.add("dispatched", "border-green-500");
                card.style.opacity = "0.75";
                completedCount++;
                document.getElementById("completed-count").innerText = completedCount;
            }
        }
    </script>
</body>
</html>
"""

with open("src/apps/shaadi-profile-toolkit/dashboard/curated_batch_200_view.html", "w") as f:
    f.write(html)

print("Successfully built curated_batch_200_view.html")
