import os
import sys
import ctypes
import subprocess
import tkinter as tk
from tkinter import messagebox

# Overwatch Middle East IP Ranges
ME_IP_RANGES = [
    "8.228.0.0/16", "34.18.0.0/16", "34.166.0.0/16", "34.0.0.0/16",
    "34.1.0.0/16", "34.165.0.0/16", "34.152.0.0/16", "34.157.0.0/16",
    "34.177.0.0/16", "35.252.0.0/16", "157.175.0.0/16", "15.184.0.0/16",
    "15.185.0.0/16", "16.24.0.0/16"
]

RULE_NAME = "OW_ME_Server_Block"

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_netsh_cmd(cmd):
    try:
        subprocess.run(cmd, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError:
        return False

def ensure_firewall_enabled():
    # Turns on all profiles (Domain, Private, Public) if any are turned off
    enable_cmd = "netsh advfirewall set allprofiles state on"
    return run_netsh_cmd(enable_cmd)

def block_me_servers():
    # Step 1: Ensure firewall itself is active
    if not ensure_firewall_enabled():
        messagebox.showerror("Error", "Could not enable Windows Firewall. Please enable it manually.")
        return

    # Step 2: Clear old instances and add rules
    unblock_all()
    ips_joined = ",".join(ME_IP_RANGES)
    outbound_cmd = f'netsh advfirewall firewall add rule name="{RULE_NAME}" dir=out action=block remoteip={ips_joined} protocol=any'
    inbound_cmd = f'netsh advfirewall firewall add rule name="{RULE_NAME}" dir=in action=block remoteip={ips_joined} protocol=any'
    
    if run_netsh_cmd(outbound_cmd) and run_netsh_cmd(inbound_cmd):
        status_label.config(text="Status: EU Server Active (ME Blocked)", fg="#4CAF50")
        messagebox.showinfo("Success", "Windows Firewall verified active.\nME blOWker successfully forced EU servers!")
    else:
        messagebox.showerror("Error", "Failed to apply firewall rules.")

def unblock_all():
    delete_cmd = f'netsh advfirewall firewall delete rule name="{RULE_NAME}"'
    run_netsh_cmd(delete_cmd)
    status_label.config(text="Status: Unblocked (Default Matchmaking)", fg="#FF5722")

# Privilege verification before opening Tkinter UI
if not is_admin():
    print("=" * 60)
    print("CRITICAL ERROR: ME blOWker requires Administrator Privileges.")
    print("Please run your terminal or executable as an administrator.")
    print("=" * 60)
    input("\nPress ENTER to close...")
    sys.exit()

# Main App Windows Configuration
root = tk.Tk()
root.title("ME blOWker")
root.geometry("450x280")
root.configure(bg="black")  
root.resizable(False, False)

# Top Banner
banner = tk.Frame(root, bg="#004d00", height=50)
banner.pack(fill="x", side="top")
banner.pack_propagate(False)

title_label = tk.Label(banner, text="ME blOWker", font=("Arial", 16, "bold"), bg="#004d00", fg="black")
title_label.pack(side="left", padx=(10, 5), pady=5)

subtitle_label = tk.Label(banner, text="An overwatch middle east server blocker", font=("Arial", 8, "bold"), bg="#004d00", fg="black")
subtitle_label.pack(side="left", padx=(0, 10), pady=15) 

# Real-time Status Indicator
status_label = tk.Label(root, text="Status: Unblocked (Default Matchmaking)", font=("Arial", 11, "italic"), bg="black", fg="#FF5722")
status_label.pack(pady=20)

# Functional Buttons
btn_block = tk.Button(root, text="Force EU Server Exclusively", font=("Arial", 11, "bold"), bg="#004d00", fg="black", 
                      activebackground="#003300", activeforeground="white", width=25, height=2, command=block_me_servers)
btn_block.pack(pady=10)

btn_unblock = tk.Button(root, text="Restore Default (Unblock ME)", font=("Arial", 10), bg="#222222", fg="white", 
                        activebackground="#444444", activeforeground="white", width=25, height=1, command=unblock_all)
btn_unblock.pack(pady=5)

# Initial State Detection
status_cmd = f'netsh advfirewall firewall show rule name="{RULE_NAME}"'
if run_netsh_cmd(status_cmd):
    status_label.config(text="Status: EU Server Active (ME Blocked)", fg="#4CAF50")

root.mainloop()
