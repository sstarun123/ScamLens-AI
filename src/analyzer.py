import joblib
from src.config import MODEL_FILE

RULES = [
    {"name":"OTP / credential request",
     "patterns":["otp","one time password","verification code","passcode","cvv","pin","password"],
     "points":40,
     "reason":"The message mentions or requests confidential authentication information.",
     "advice":"Never share an OTP, PIN, CVV or password with another person."},
    {"name":"Upfront payment request",
     "patterns":["registration fee","processing fee","pay now","send money","pay a fee","deposit"],
     "points":25,
     "reason":"The message asks for money or an advance payment.",
     "advice":"Do not pay an unexpected fee. Verify the organisation independently."},
    {"name":"Urgency or threat",
     "patterns":["immediately","urgent","today only","account will be blocked",
                 "account suspended","last warning","within 24 hours"],
     "points":15,
     "reason":"Urgent or threatening language may pressure the recipient into acting quickly.",
     "advice":"Pause and verify the claim using an official channel."},
    {"name":"Prize or reward claim",
     "patterns":["you won","you have won","won the prize","won a prize",
                 "prize of","claim your prize","lottery","free reward","cash prize"],
     "points":20,
     "reason":"An unexpected prize or reward claim can be used to lure people into sharing information or paying money.",
     "advice":"Do not share an OTP or pay a fee to claim an unexpected prize. Verify independently."},
    {"name":"Link included",
     "patterns":["http://","https://","www."],
     "points":10,
     "reason":"The message contains a web link that should be checked carefully.",
     "advice":"Avoid unexpected links. Visit the organisation's official website yourself."},
    {"name":"Remote access / app installation",
     "patterns":["install this app","download this app","screen sharing",
                 "remote access","anydesk","teamviewer"],
     "points":20,
     "reason":"The message may request remote access or installation of an app.",
     "advice":"Do not install remote-access apps at an unknown person's request."}
]
CATEGORY_RULES = {
    "Banking / OTP phishing":["bank","account","otp","kyc","blocked","suspended","upi"],
    "Job / recruitment scam":["job","work from home","salary","registration fee","recruitment","selected"],
    "Prize / lottery scam":["lottery","prize","winner","reward","won"],
    "Payment / refund scam":["refund","payment","transfer","deposit","processing fee","upi"],
    "Account / login phishing":["login","password","verify account","sign in","credential"]
}
PROTECTIVE_CONTEXT = [
    "never share","do not share","don't share","dont share",
    "never send","do not send","don't send","dont send",
    "never give","do not give","don't give","dont give"
]

def load_model():
    if not MODEL_FILE.exists():
        raise FileNotFoundError("Trained model not found. Run: python -m src.train_model")
    return joblib.load(MODEL_FILE)

def analyse_message(message, pipeline):
    text = message.strip()
    if not text:
        raise ValueError("Please enter a message to analyse.")
    lower = text.lower()
    ml_value = int(pipeline.predict([text])[0])
    ml_prediction = "Spam" if ml_value == 1 else "Ham"
    protective = any(phrase in lower for phrase in PROTECTIVE_CONTEXT)

    indicators = []
    for rule in RULES:
        matched = [p for p in rule["patterns"] if p in lower]
        if rule["name"] == "OTP / credential request" and protective:
            matched = []
        if matched:
            indicators.append({
                "name":rule["name"], "matched_phrases":matched,
                "points":rule["points"], "reason":rule["reason"],
                "advice":rule["advice"]
            })

    names = {item["name"] for item in indicators}
    rule_score = min(100, sum(item["points"] for item in indicators))
    combo_bonus = 20 if ("OTP / credential request" in names
                         and "Prize or reward claim" in names) else 0
    risk_score = min(100, rule_score + combo_bonus)
    if ml_value == 1:
        risk_score = max(risk_score, 35)

    high_risk_rule = ("OTP / credential request" in names
                      or "Upfront payment request" in names
                      or risk_score >= 50)
    overall_suspicious = bool(ml_value == 1 or high_risk_rule)

    risk_level = "Low" if risk_score <= 30 else ("Medium" if risk_score <= 60 else "High")
    category_hits = {
        category:[word for word in words if word in lower]
        for category, words in CATEGORY_RULES.items()
    }
    category_hits = {k:v for k,v in category_hits.items() if v}
    category = (max(category_hits, key=lambda k: len(category_hits[k]))
                if category_hits else "Unclassified / general message")

    if indicators:
        explanation = ("The listed indicators matched the message. They are reasons "
                       "to verify it, not proof that it is fraudulent.")
    elif ml_value == 1:
        explanation = ("The text classifier found patterns similar to spam examples "
                       "in its training data. No configured rule-based indicator matched.")
    else:
        explanation = ("No configured suspicious indicators matched and the classifier "
                       "predicted ham. This does not guarantee that the message is safe.")

    return {
        "ml_prediction":ml_prediction, "is_suspicious":overall_suspicious,
        "risk_score":int(risk_score), "risk_level":risk_level,
        "category":category, "indicators":indicators, "explanation":explanation
    }
