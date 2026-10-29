import json

candidates = [
    {
        "pid": "USH90461522",
        "name": "Sharada Ns",
        "score": 33.0,
        "age": 30,
        "height": "5'7\"",
        "mother_tongue": "Telugu",
        "caste": "Kshatriya/Raju/Varma",
        "city": "Bengaluru",
        "occupation": "Electronics / Telecom Engineer",
        "income": "INR 15 Lakh to 20 Lakh",
        "managed_by": "Parent",
        "about": "Homoeopathy physician father, software engineer brother. Wants match raised/settled in Bangalore with good job, no dowry, no abroad."
    },
    {
        "pid": "SSHk5058072",
        "name": "Sanghamitra Kasina",
        "score": 33.0,
        "age": 29,
        "height": "5'4\"",
        "mother_tongue": "Telugu",
        "caste": "Devanga",
        "city": "Hyderabad",
        "occupation": "Doctor (MD Anesthesiology)",
        "income": "INR 4 Lakh to 7 Lakh",
        "managed_by": "Parent",
        "about": "Pursuing MD Anesthesiology. Optimistic personality adored by all."
    },
    {
        "pid": "iSH02543438",
        "name": "Ragnee Mantripragada",
        "score": 33.0,
        "age": 25,
        "height": "5'3\"",
        "mother_tongue": "Telugu",
        "caste": "Brahmin - Niyogi",
        "city": "Hyderabad",
        "occupation": "Validation Engineer (Mechanical Engg)",
        "income": "INR 7 Lakh to 10 Lakh",
        "managed_by": "Parent",
        "about": "Validation Engineer at Dr. Reddy's Lab, ex-Mitsubishi Power. Father Safety Exec at Aurobindo Pharma, mother CBSE teacher."
    },
    {
        "pid": "9SHa2366696",
        "name": "Kamali Varikunta",
        "score": 33.0,
        "age": 26,
        "height": "5'6\"",
        "mother_tongue": "Telugu",
        "caste": "Gandla",
        "city": "Andhra Pradesh",
        "occupation": "Software Professional",
        "income": "Confidential",
        "managed_by": "Self",
        "about": "Simplicity, humility, caring, supportive, fun-loving, educated and confident."
    },
    {
        "pid": "6SH32663486",
        "name": "Shivani Naidu",
        "score": 33.0,
        "age": 29,
        "height": "5'5\"",
        "mother_tongue": "Telugu",
        "caste": "Balija - Naidu",
        "city": "Houston, Texas",
        "occupation": "Team Member / Staff",
        "income": "Confidential",
        "managed_by": "Parent",
        "about": "Living in USA, optimistic personality, looking for kind-natured, mature individual."
    },
    {
        "pid": "VSH23985435",
        "name": "Jahnavi Taskani",
        "score": 31.0,
        "age": 32,
        "height": "5'3\"",
        "mother_tongue": "Telugu",
        "caste": "Besta",
        "city": "Bengaluru",
        "occupation": "Software Developer / MBA",
        "income": "INR 30 Lakh to 50 Lakh",
        "managed_by": "Self",
        "about": "Independent, MBA, ambitious, badminton, travel to Munnar/Europe dreams, loves cooking wholesome meals, close family bond."
    }
]

def generate_message(c):
    pid = c['pid']
    name = c['name']
    first_name = name.split()[0]
    score = c['score']
    ht = c['height']
    managed = c['managed_by']
    
    if pid == 'USH90461522':
        return (
            f"Namaste Uncle & Aunty,\n\n"
            f"I came across Sharada’s profile and was very impressed reading about her engineering career in Bengaluru and your family's principled values. Uncle, your dedicated background as a practicing Homoeopathy physician and your grounded, dowry-free perspective truly command deep respect.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect). Working with global enterprise data systems gives me 100% remote flexibility, making it seamless for me to base or settle in Bengaluru without geographic constraints. Coming from a cultured Telugu family with Warangal roots, we believe strongly in mutual respect, simplicity, and lifelong partnership with zero male ego.\n\n"
            f"At 6'0\", our heights complement each other naturally (5'7\"). Out of respect for tradition, we also checked our astrological alignment: it was a delightful blessing to see our horoscopes align at an extraordinary {score} / 36 Gunas (Uttama tier—top 0.1% compatibility with zero doshas).\n\n"
            f"If our profile aligns with your aspirations, we would be delighted to share our family details and connect.\n\n"
            f"Warm regards,\nPradeep Thallapelly\nHyderabad / Bengaluru"
        )
    elif pid == 'SSHk5058072':
        return (
            f"Namaste Uncle & Aunty,\n\n"
            f"I came across Sanghamitra’s profile and was very impressed reading about her noble medical path pursuing MD Anesthesiology in Hyderabad, as well as her optimistic, cheerful nature.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad). Leading cloud data architecture allows me complete remote flexibility. Having deep respect for medical professionals and the dedication medicine demands, I believe marriage is an equal partnership of mutual encouragement where there is zero ego and each partner champions the other's noble work.\n\n"
            f"At 6'0\", our heights complement each other well (5'4\"). While mutual character, respect, and values always come first, traditional harmony was also checked: our horoscopes align at an extraordinary {score} / 36 Gunas (Uttama tier with zero doshas).\n\n"
            f"We would be honored to exchange family details and take conversations forward.\n\n"
            f"Warm regards,\nPradeep Thallapelly\nHyderabad / Warangal"
        )
    elif pid == 'iSH02543438':
        return (
            f"Namaste Uncle & Aunty,\n\n"
            f"I came across Ragnee’s profile and was very impressed reading about her journey as a Validation Engineer at Dr. Reddy's Laboratories and previously at Mitsubishi Power. Your family's strong grounding in education, integrity, and humility in Hyderabad resonates deeply.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad). Coming from an educated Telugu family with Warangal roots, I value close family bonds, continuous learning, and an equal partnership built on mutual respect and shared growth.\n\n"
            f"At 6'0\", our heights complement each other naturally (5'3\"). While individual wavelength and family values are paramount, it was also a reassuring blessing to see our horoscopes align at an exceptional {score} / 36 Gunas (Uttama tier—top 0.1% compatibility with zero doshas).\n\n"
            f"We would be delighted to connect and share more details between our families.\n\n"
            f"Warm regards,\nPradeep Thallapelly\nHyderabad"
        )
    elif pid == '9SHa2366696':
        return (
            f"Hi Kamali!\n\n"
            f"Came across your profile and really appreciated how you emphasized simplicity, humility, and positive energy in your bio—those qualities truly stand out.\n\n"
            f"I am Pradeep—30, 6'0\", working as a Senior Data Architect with 100% remote flexibility. I value an active, healthy lifestyle, intellectual curiosity, and building an equal partnership where two supportive, fun-loving individuals grow together with zero ego.\n\n"
            f"I know in modern matrimony many people don't place much weight on astrology—and I completely agree that genuine communication and emotional wavelength must always come first. That said, I personally hold a quiet appreciation for it, and curiosity led to checking our compatibility: it was a delightful surprise to see our horoscopes align at an extraordinary {score} / 36 Gunas (Uttama tier, top 0.1% compatibility).\n\n"
            f"Whether as rare cosmic harmony or simply a wonderful coincidence, it felt like an auspicious reason to say hello! Would love to connect and chat.\n\n"
            f"Warm regards,\nPradeep Thallapelly"
        )
    elif pid == '6SH32663486':
        return (
            f"Namaste Uncle & Aunty,\n\n"
            f"I came across Shivani’s profile and was very happy reading about her optimistic personality and career in Houston, Texas.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect). Working extensively with US and global enterprise cloud data systems gives me 100% remote flexibility and international work mobility. Coming from a warm Telugu family, I value maturity, kindness, family closeness, and an equal partnership of mutual encouragement.\n\n"
            f"At 6'0\", our heights complement each other nicely (5'5\"). While personal character and family connection always take precedence, it was also wonderful to see our horoscopes align at an exceptional {score} / 36 Gunas (Uttama tier with zero doshas).\n\n"
            f"We would be glad to exchange horoscopes and family details to explore this further.\n\n"
            f"Warm regards,\nPradeep Thallapelly\nHyderabad / Global Remote"
        )
    elif pid == 'VSH23985435':
        return (
            f"Hi Jahnavi!\n\n"
            f"Came across your profile and loved reading your bio—your independent mindset, career drive (combining tech with an MBA), love for badminton and travel (Munnar & European bucket list!), and appreciation for wholesome home-cooked meals really resonated.\n\n"
            f"I am Pradeep—30, 6'0\", Senior Data Architect based in Hyderabad/Bengaluru with 100% remote flexibility. I lead an active, disciplined lifestyle, share that same passion for steady progress and ambitious milestones, and believe strongly in an equal partnership with zero ego and plenty of shared laughter.\n\n"
            f"I know in modern life many people don't focus on astrology—and I completely agree that mutual wavelength, shared vision, and emotional maturity come first. That said, I hold a quiet appreciation for it, and it was a fantastic surprise to see our horoscopes align at a rare {score} / 36 Gunas (Uttama tier with zero doshas).\n\n"
            f"Whether as celestial synergy or just an auspicious coincidence, it felt like a great reason to connect! Would love to chat and see if our conversation flows naturally.\n\n"
            f"Warm regards,\nPradeep Thallapelly"
        )

for c in candidates:
    print("=" * 60)
    print(f"CANDIDATE: {c['name']} ({c['pid']}) - Score: {c['score']}/36 Gunas")
    print("=" * 60)
    msg = generate_message(c)
    print(msg)
    print(f"\n[Character count: {len(msg)}]")
