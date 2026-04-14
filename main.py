import requests, smtplib, time
import datetime as dt


EMAIL = "your-email-here"
PASSWORD = "smtplib-password-here" # Get from your email provider

MY_LAT = 35.148659
MY_LONG = -81.862373

SUNSET_URL = "https://api.sunrise-sunset.org/json"
ISS_URL = "http://api.open-notify.org/iss-now.json"

# My position is within +5 or -5 degrees of the ISS position.

def is_iss_overhead():
    response = requests.get(ISS_URL)
    response.raise_for_status()
    data = response.json()

    iss_latitude = float(data["iss_position"]["latitude"])
    iss_longitude = float(data["iss_position"]["longitude"])

    # If the ISS is close to my current position
    if MY_LAT-5 <= iss_latitude <= MY_LAT+5 or MY_LONG-5 <= iss_longitude <= MY_LONG+5:
        return True

def is_night():
    parameters = {
        "lat": MY_LAT,
        "lng": MY_LONG,
        "formatted": 0,
    }

    response = requests.get(url=SUNSET_URL, params=parameters)
    response.raise_for_status()
    data = response.json()

    sunrise = int(data["results"]["sunrise"].split("T")[1].split(":")[0])
    sunset = int(data["results"]["sunset"].split("T")[1].split(":")[0])

    time_now = dt.datetime.now()
    hour = time_now.hour

    if hour >= sunset or hour <= sunrise:
        return True

while True:
    time.sleep(60)
    if is_iss_overhead() and is_night(): # it is currently dark and the ISS is overhead
        with smtplib.SMTP() as connection: # email me to tell me to look up.
            connection.starttls("smtp.gmail.com")
            connection.login(user=EMAIL, password=PASSWORD)
            connection.sendmail(to_addrs=EMAIL,
                                from_addr=EMAIL,
                                msg="Subject: Look Up\n\n"
                                "The ISS is above you, look up now.")

# BONUS: run the code every 60 seconds
