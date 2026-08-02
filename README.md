# Robotic Ecosystem for Automated Dietary Tracking & Preventative Healthcare

This project brings together a Raspberry Pi, a camera-based AI model, and a Firebase-connected dashboard to automatically detect food items, estimate nutrition, and support healthier dietary habits.

## Project overview
- Captures food images using a Raspberry Pi camera
- Uses an AI model to identify fruits and food items
- Displays status and results on an OLED screen
- Sends commands and updates between the Pi and the web dashboard through Firebase
- Helps users monitor food intake in a simple, automated way

**Links:**
- [Working Demo Video](https://youtu.be/QwMyVT-8KPY?si=Mo4RY0cRH1SdrIW0)
- [PPT](https://docs.google.com/presentation/d/1Fmw8wtiQhUKi0XEeNlZmayT-3h-UXNnG/edit?slide=id.p1#slide=id.p1)
- [PPT Explanation Video](https://youtu.be/QwMyVT-8KPY?si=ogDcey254EavKRk6)
- [Website](https://smarttray-ai.web.app)

## Steps to run

### 1. Hardware required
- Raspberry Pi 5 with Raspberry Pi OS Bookworm
- Raspberry Pi Camera 3
- 128x64 I2C OLED display at address `0x3C`
- Optional/future: HX711 + 5kg load cell (for now 120 g is taken as default)
- Internet through Wi-Fi or Ethernet

### 2. OLED wiring
- OLED VCC  -> Raspberry Pi Physical Pin 1 (3.3V)
- OLED GND  -> Raspberry Pi Physical Pin 6 (GND)
- OLED SDA  -> Raspberry Pi Physical Pin 3 (GPIO 2 / SDA)
- OLED SCL  -> Raspberry Pi Physical Pin 5 (GPIO 3 / SCL)

### 3. Connect to Raspberry Pi
From laptop terminal:
```bash
ssh tiox@raspberrypi.local
```

If hostname does not work, find IP and use:
```bash
ssh tiox@<PI_IP>
```

### 4. Activate Python environment
```bash
source oled_env/bin/activate
```

### 5. Verify OLED
```bash
python display_test.py
```

### 6. Verify camera
```bash
rpicam-still -n -t 1000 -o test.jpg
```

### 7. Verify AI model
```bash
python test_model.py
```

### 8. Run the main AI agent manually
```bash
python main.py
```

#### Expected behavior:
- OLED shows Ready / Waiting
- Website button sends command through Firebase
- Pi captures image using camera
- Model detects fruit
- System calculates nutrition using weight and nutrition database
- Result is uploaded to Firebase
- Website dashboard updates live

### 9. Website control flow
1. Open the Firebase-hosted SmartTray AI website.
2. Login with the project user account.
3. Click: **Start Raspberry Pi Scan**

### 10. Auto-start service commands
Check service status:
```bash
sudo systemctl status base-analyse.service
```

Start service:
```bash
sudo systemctl start base-analyse.service
```

Stop service:
```bash
sudo systemctl stop base-analyse.service
```

Restart service:
```bash
sudo systemctl restart base-analyse.service
```

View logs:
```bash
journalctl -u base-analyse.service -f
```

### 11. Service details
The service is configured at:
`/etc/systemd/system/base-analyse.service`

It runs the Python program on boot for 3 minutes using `RuntimeMaxSec=180`.
After stopping, `clear_oled.py` clears the OLED display.

### 12. Clear OLED manually
```bash
source oled_env/bin/activate
python clear_oled.py
```

### 13. Deploy website after modifying files
From laptop project folder:
```bash
cd ~/cse/smarttray-ai
firebase deploy
```

### 14. Firebase paths used
- **User food history:** `users/{UID}/food_logs`
- **Website to Pi command:** `users/{UID}/device_command`
- **Pi status updates:** `users/{UID}/device_status`

### 15. Troubleshooting
**If website button does not trigger Pi:**
- Check Pi service logs: `journalctl -u base-analyse.service -f`
- Check UID in `main.py` matches Firebase user UID
- Check Firebase `device_command` path is updated
- Check internet connection on Pi

**If model import fails:**
```bash
source oled_env/bin/activate
pip install -r requirements.txt
```

**If camera fails:**
```bash
rpicam-still -n -t 1000 -o test.jpg
```

**If OLED stays on after stopping service:**
```bash
python clear_oled.py
```
