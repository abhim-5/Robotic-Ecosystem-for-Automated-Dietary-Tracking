import os
import time
import json
from datetime import datetime

from fruit_detector import NutritionalFruitDetector

from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from luma.core.render import canvas

import firebase_admin
from firebase_admin import credentials, db


# ---------- OLED ----------
serial = i2c(port=1, address=0x3C)
device = ssd1306(serial, width=128, height=64)


def oled_show(l1="", l2="", l3="", l4=""):
    with canvas(device) as draw:
        draw.text((0, 0), str(l1), fill="white")
        draw.text((0, 16), str(l2), fill="white")
        draw.text((0, 32), str(l3), fill="white")
        draw.text((0, 48), str(l4), fill="white")


# ---------- FIREBASE ----------
UID = "wA5q2NSHUlY349YyXb3MhjlAMlo1"

cred = credentials.Certificate("firebase_key.json")
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://smarttray-ai-default-rtdb.firebaseio.com"
})


def set_status(state, msg):
    db.reference(f"users/{UID}/device_status").set({
        "state": state,
        "message": msg,
        "time": datetime.now().isoformat()
    })


def reset_command():
    db.reference(f"users/{UID}/device_command").update({
        "scan_requested": False,
        "completed_at": datetime.now().isoformat()
    })


def upload(food, conf, weight, nutrition):
    db.reference(f"users/{UID}/food_logs").push({
        "timestamp": datetime.now().isoformat(),
        "food_name": food,
        "confidence": conf,
        "weight_g": weight,
        "nutrition": nutrition
    })


# ---------- MODEL ----------
detector = NutritionalFruitDetector("best_ncnn_model")


# ---------- CAMERA ----------
def capture():
    oled_show("Capturing...", "Do not move", "Please wait")
    set_status("capturing", "Capturing image")

    os.system("rpicam-still -n -t 1000 -o capture.jpg --width 640 --height 480")
    return "capture.jpg"


# ---------- WEIGHT DUMMY ----------
def get_weight():
    oled_show("Reading weight...", "Keep stable")
    set_status("weighing", "Reading weight")
    time.sleep(1)
    return 120.0


# ---------- HELPERS ----------
def clean(name):
    return name.strip().lower().replace(" ", "_")


nutrition_db = {
    "apple": {"calories": 52, "protein_g": 0.3, "carbs_g": 13.8, "fat_g": 0.2},
    "avocado": {"calories": 160, "protein_g": 2.0, "carbs_g": 8.5, "fat_g": 14.7},
    "banana": {"calories": 89, "protein_g": 1.1, "carbs_g": 22.8, "fat_g": 0.3},
    "coconut": {"calories": 354, "protein_g": 3.3, "carbs_g": 15.2, "fat_g": 33.5},
    "dragonfruit": {"calories": 57, "protein_g": 0.4, "carbs_g": 15.2, "fat_g": 0.1},
    "dua_luoi": {"calories": 34, "protein_g": 0.8, "carbs_g": 8.2, "fat_g": 0.2},
    "durian": {"calories": 147, "protein_g": 1.5, "carbs_g": 27.1, "fat_g": 5.3},
    "guava": {"calories": 68, "protein_g": 2.6, "carbs_g": 14.3, "fat_g": 1.0},
    "jackfruit": {"calories": 95, "protein_g": 1.7, "carbs_g": 23.3, "fat_g": 0.6},
    "lychee": {"calories": 66, "protein_g": 0.8, "carbs_g": 16.5, "fat_g": 0.4},
    "mango": {"calories": 60, "protein_g": 0.8, "carbs_g": 15.0, "fat_g": 0.4},
    "mangosteen": {"calories": 73, "protein_g": 0.4, "carbs_g": 18.0, "fat_g": 0.6},
    "orange": {"calories": 47, "protein_g": 0.9, "carbs_g": 11.8, "fat_g": 0.1},
    "papaya": {"calories": 43, "protein_g": 0.5, "carbs_g": 10.8, "fat_g": 0.3},
    "pear": {"calories": 57, "protein_g": 0.4, "carbs_g": 15.2, "fat_g": 0.1},
    "pineapple": {"calories": 50, "protein_g": 0.5, "carbs_g": 13.1, "fat_g": 0.1},
    "pomegranate": {"calories": 83, "protein_g": 1.7, "carbs_g": 18.7, "fat_g": 1.2},
    "strawberry": {"calories": 32, "protein_g": 0.7, "carbs_g": 7.7, "fat_g": 0.3},
    "watermelon": {"calories": 30, "protein_g": 0.6, "carbs_g": 7.6, "fat_g": 0.2}
}


def calc(food, weight):
    base = nutrition_db[food]
    factor = weight / 100

    return {
        "calories": round(base["calories"] * factor, 1),
        "protein_g": round(base["protein_g"] * factor, 1),
        "carbs_g": round(base["carbs_g"] * factor, 1),
        "fat_g": round(base["fat_g"] * factor, 1)
    }


# ---------- SCAN ----------
def run_scan():
    try:
        img = capture()

        oled_show("Analysing...", "Running AI")
        set_status("analysing", "Running model")

        result = detector.analyze_fruit(img)
        data = json.loads(result)

        print("Model output:", data)

        if "error" in data:
            oled_show("No fruit found", "Try again")
            set_status("invalid", "No fruit found")
            time.sleep(4)
            return

        food = clean(data["food_name"])
        conf = float(data["confidence"])

        if food not in nutrition_db:
            oled_show("Unknown food", food[:18])
            set_status("invalid", "Food not in DB")
            time.sleep(4)
            return

        oled_show("Detected:", food[:18], f"Conf: {conf:.2f}")
        time.sleep(2)

        weight = get_weight()
        nutrition = calc(food, weight)

        oled_show("Uploading...", "Sending data")
        set_status("uploading", "Uploading result")

        upload(food, conf, weight, nutrition)

        oled_show("Done!", food[:18], f"{nutrition['calories']} kcal")
        set_status("done", "Scan completed")

        print("Uploaded:", food, weight, nutrition)
        time.sleep(8)

    except Exception as e:
        print("Scan error:", e)
        oled_show("Scan Error", str(e)[:18])
        set_status("error", str(e))
        time.sleep(5)

    finally:
        reset_command()


# ---------- MAIN LOOP ----------
oled_show("BASE ANALYSE", "Ready", "Waiting...")
set_status("ready", "Waiting for command")

print("Waiting for web command...")

last_command_id = None

while True:
    try:
        cmd = db.reference(f"users/{UID}/device_command").get()

        if cmd:
            scan_requested = cmd.get("scan_requested")
            command_id = cmd.get("command_id")

            if scan_requested is True and command_id != last_command_id:
                last_command_id = command_id

                print("Command received:", command_id)
                oled_show("Command Recvd", "Starting scan")
                set_status("starting", "Command received")

                time.sleep(1)
                run_scan()

                oled_show("BASE ANALYSE", "Ready", "Waiting...")
                set_status("ready", "Waiting for command")

        time.sleep(1)

    except KeyboardInterrupt:
        oled_show("Stopped")
        print("Stopped by user")
        break

    except Exception as e:
        print("Loop error:", e)
        oled_show("Loop Error", str(e)[:18])
        set_status("error", str(e))
        time.sleep(3)
