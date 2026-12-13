class Config:
    TOKEN = ""

    EXTENSIONS = (
        "cogs.moderation",
        "cogs.utility",
        "cogs.fun",
        "cogs.ticket",
        "cogs.music",
        "cogs.giveaway",
        "cogs.verify",
        "cogs.suggestion"
    )

    EDT = 10 #error_delete_time
    WDT = 20 #working_delete_time

    ownersId = [0]

    class Moderation:
        MaxNukeAmount = 300

    class Verify:
        FontPath = r".\captcha.ttf"

    class DB:
        TicketDB = r".\tickets.json"
        GiveawayDB = r".\giveaways.json"
        VerifyDB = r".\verify.json"
        SuggestionDB = r".\suggestions.json"
