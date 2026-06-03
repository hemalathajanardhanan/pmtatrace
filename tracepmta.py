import tkinter as tk
from threading import Thread
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import re
import time

running = False
driver = None


def start_monitor():
    global running

    if running:
        return

    server = server_entry.get().strip().lower()
    pmta_name = pmta_entry.get().strip()
    ip = ip_entry.get().strip()

    if not server:
        status_label.config(text="Enter server")
        return

    if not pmta_name:
        status_label.config(text="Enter PMTA name")
        return

    if not ip:
        status_label.config(text="Enter IP address")
        return

    running = True

    Thread(
        target=monitor,
        args=(server, pmta_name, ip),
        daemon=True
    ).start()


def stop_monitor():
    global running
    global driver

    running = False

    try:
        if driver:
            driver.quit()
    except:
        pass


def monitor(server, pmta_name, ip):
    global running
    global driver

    url = f"http://{server}.dotx.my:4737/command"

    last_range = ""

    try:
        driver = webdriver.Chrome()
        driver.get(url)

        while running:

            try:
                input_box = driver.find_element(
                    By.TAG_NAME,
                    "input"
                )

                command = (
                    f"pmta trace aol.com/"
                    f"{pmta_name}_{ip}"
                )

                input_box.clear()
                input_box.send_keys(command)
                input_box.send_keys(Keys.ENTER)

                time.sleep(1)

                page = driver.page_source

                match = re.search(
                    r"\.mail\.(bf1|ne1|gq1)\.",
                    page,
                    re.IGNORECASE
                )

                if match:
                    current = match.group(1).upper()

                    if current != last_range:
                        last_range = current
                        range_label.config(text=current)

                else:
                    range_label.config(text="NOT FOUND")

            except Exception as e:
                range_label.config(text=f"ERROR")

            time.sleep(2)

    finally:
        try:
            driver.quit()
        except:
            pass

        running = False


# ---------------- UI ---------------- #

root = tk.Tk()
root.title("PMTA AOL Range Monitor")
root.geometry("450x350")

tk.Label(root, text="Server").pack(pady=5)

server_entry = tk.Entry(root, width=30)
server_entry.insert(0, "dx53")
server_entry.pack()

tk.Label(root, text="PMTA Name").pack(pady=5)

pmta_entry = tk.Entry(root, width=30)
pmta_entry.insert(0, "default")
pmta_entry.pack()

tk.Label(root, text="IP Address").pack(pady=5)

ip_entry = tk.Entry(root, width=30)
ip_entry.pack()

tk.Button(
    root,
    text="Start Monitoring",
    command=start_monitor
).pack(pady=10)

tk.Button(
    root,
    text="Stop",
    command=stop_monitor
).pack()

status_label = tk.Label(root, text="")
status_label.pack()

tk.Label(root, text="Active Range").pack(pady=10)

range_label = tk.Label(
    root,
    text="Waiting...",
    font=("Arial", 24)
)
range_label.pack()

root.mainloop()
