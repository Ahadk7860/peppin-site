# /science — the research the homepage summarises, with sources.
#
# Everything here describes published findings about goal pursuit in general, and how Peppin's
# design applies them. It does NOT claim Peppin itself has been studied, and it deliberately
# omits the homepage's retention chart, which the design handoff marks as placeholder data.
# Product statements were checked against guppin/main (check-ins at a chosen time, logging by
# text, shells/XP and companion growth).

PAGE = {
    "seo": {
        "path": "/science",
        "title": "The Science of Habit Tracking: Plans, Accountability, Rewards",
        "description": "Three research findings about sticking to goals — specific plans, "
                       "tracking your progress, and immediate rewards — and how the Peppin habit "
                       "tracker is built around them.",
    },
    "eyebrow": "The science",
    "h1": "The science behind Peppin",
    "lede": [
        "Most habits don't fail for lack of motivation. They fail because the plan is vague, "
        "nobody notices when a day is missed, and the payoff is months away.",
        "Decades of research on goal pursuit point to three things that help. Peppin, a "
        "[habit tracker with an accountability companion](/), is designed around all three.",
    ],
    "sections": [
        {
            "id": "make-it-specific",
            "title": "1. Make it specific",
            "blocks": [
                ("p", "“I want to exercise more” is a wish. “I'll go to the gym after work at 6” is a plan. "
                      "Deciding in advance what you'll do, and when or where you'll do it, is one of the "
                      "most reliable ways to close the gap between intending and doing. Researchers call "
                      "these if-then plans, or implementation intentions."),
                ("evidence", "The research",
                 "A meta-analysis of 94 independent tests found that forming specific “if X happens, "
                 "I'll do Y” plans had a medium-to-large positive effect on goal attainment.",
                 "Gollwitzer, P. M., & Sheeran, P. (2006). Implementation intentions and goal achievement: "
                 "A meta-analysis of predictive effects. Advances in Experimental Social Psychology, 38."),
                ("peppin",
                 "When you start a habit with Peppin, it asks what you're going to do and when, then "
                 "checks in at the time you chose, so the plan exists somewhere other than your head."),
            ],
        },
        {
            "id": "stay-accountable",
            "title": "2. Stay accountable",
            "blocks": [
                ("p", "It's easy to believe you're on track when you aren't keeping count. Monitoring "
                      "progress, even just noting whether you did the thing today, turns a fuzzy "
                      "impression into something you can act on."),
                ("evidence", "The research",
                 "A meta-analysis of 138 studies involving 19,951 participants found that interventions "
                 "which increased how often people monitored their progress improved goal attainment, "
                 "with larger effects when progress was physically recorded or reported to someone else.",
                 "Harkin, B., Webb, T. L., Chang, B. P. I., Prestwich, A., Conner, M., Kellar, I., Benn, Y., "
                 "& Sheeran, P. (2016). Does monitoring goal progress promote goal attainment? A "
                 "meta-analysis of the experimental evidence. Psychological Bulletin, 142(2)."),
                ("peppin",
                 "You tell Peppin what you did in a text, and it records it, so every day you show "
                 "up is written down. Text “dashboard” any time to see your progress in one place."),
            ],
        },
        {
            "id": "reward-it-now",
            "title": "3. Reward it now",
            "blocks": [
                ("p", "The benefits of most good habits arrive slowly: fitness over months, a finished "
                      "book over weeks. Meanwhile, skipping today costs nothing you can feel. That "
                      "imbalance is why long-term goals are so easy to postpone."),
                ("evidence", "The research",
                 "Across several studies, including ones on exercise and studying, how much people "
                 "enjoyed a goal-related activity in the moment predicted whether they stuck with it "
                 "better than how much they valued its delayed benefits.",
                 "Woolley, K., & Fishbach, A. (2017). Immediate rewards predict adherence to long-term "
                 "goals. Personality and Social Psychology Bulletin, 43(2)."),
                ("peppin",
                 "Every time you show up, you earn something straight away: shells and progress "
                 "toward Peppin's next growth stage, plus clothes and rooms to spend them on. The "
                 "reward lands today, not six months from now."),
            ],
        },
        {
            "id": "what-this-means",
            "title": "What this does and doesn't mean",
            "blocks": [
                ("p", "These are findings about how people pursue goals in general. They aren't studies "
                      "of Peppin, and no app can promise a particular result. Specific plans, keeping "
                      "track, and small immediate rewards reliably tilt the odds in your favour, and "
                      "Peppin exists to make all three effortless."),
                ("p", "Peppin supports everyday habits and wellness. It isn't medical advice. If your "
                      "habit relates to a health condition, talk to a qualified professional."),
                ("p", "Ready to try it? Start with one habit on the [Peppin homepage](/), or read "
                      "[how reminders, logging and check-ins work](/support) on our support page."),
            ],
        },
        {
            "id": "references",
            "title": "References",
            "blocks": [
                ("refs", [
                    "Gollwitzer, P. M., & Sheeran, P. (2006). Implementation intentions and goal achievement: "
                    "A meta-analysis of predictive effects. Advances in Experimental Social Psychology, 38, 69–119.",
                    "Harkin, B., Webb, T. L., Chang, B. P. I., Prestwich, A., Conner, M., Kellar, I., Benn, Y., & "
                    "Sheeran, P. (2016). Does monitoring goal progress promote goal attainment? A meta-analysis "
                    "of the experimental evidence. Psychological Bulletin, 142(2), 198–229.",
                    "Woolley, K., & Fishbach, A. (2017). Immediate rewards predict adherence to long-term goals. "
                    "Personality and Social Psychology Bulletin, 43(2), 151–162.",
                ]),
            ],
        },
    ],
}
