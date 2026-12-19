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
        MaxNukeAmount = 150

    class Verify:
        FontPath = r".\captcha.ttf"

    class DB:
        TicketDB = r".\db\tickets.json"
        GiveawayDB = r".\db\giveaways.json"
        VerifyDB = r".\db\verify.json"
        SuggestionDB = r".\db\suggestions.json"
