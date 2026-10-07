from pathlib import Path
import re
import time
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

import pyautogui


def select_folder(title):
    root = tk.Tk()
    root.withdraw()

    folder = filedialog.askdirectory(
        title=title
    )

    root.destroy()
    return folder


def extract_account_number(filename):
    """
    Expected filename:

    ACTSTMT_YYYYMMDD_bankaccountnumber_timestamp.pdf

    Example:

    ACTSTMT_20260930_123456789_153022.pdf
    """

    pattern = r"^ACTSTMT_\d{8}_(\d+)_\d+\.pdf$"

    match = re.match(
        pattern,
        filename,
        re.IGNORECASE
    )

    if match:
        return match.group(1)

    return None


def print_one_pdf(pdf_file, output_file):
    print(f"Opening: {pdf_file.name}")

    subprocess.Popen(
        ["cmd", "/c", "start", "", str(pdf_file)],
        shell=False
    )

    time.sleep(5)

    print("Opening print dialog...")
    pyautogui.hotkey("ctrl", "p")
    time.sleep(3)

    print("Selecting Microsoft Print to PDF...")
    pyautogui.press("home")
    time.sleep(0.5)
    pyautogui.press("down")
    time.sleep(0.5)
    pyautogui.press("enter")
    time.sleep(2)

    print("Clicking Print...")
    
    pyautogui.click(1245, 1016)
    time.sleep(3)

    print("Save As window should now be open.")

    # Enter the complete output path
    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.5)

    pyautogui.write(str(output_file.parent), interval=0.005)
    pyautogui.press("enter")
    time.sleep(2)

    pyautogui.hotkey("ctrl", "a")
    pyautogui.write(output_file.name, interval=0.05)
    pyautogui.press("enter")

    time.sleep(8)

    print("Checking output file...")

    if output_file.exists():
        print(f"SUCCESS: {output_file.name}")
        return True
    else:
        print(f"ERROR: Output file was not created: {output_file}")
        return False



def main():

    print("BANK STATEMENT PRINTER - V2")
    print("=" * 60)

    source_folder = select_folder(
        "Select Source Bank Statement Folder"
    )

    if not source_folder:

        print("No source folder selected.")

        return

    output_folder = select_folder(
        "Select Output Folder"
    )

    if not output_folder:

        print("No output folder selected.")

        return

    source_path = Path(source_folder)

    output_path = Path(output_folder)

    pdf_files = sorted(
        source_path.glob("ACTSTMT_*.pdf")
    )

    if not pdf_files:

        messagebox.showwarning(
            "No Statements Found",
            "No ACTSTMT_*.pdf files were found."
        )

        return

    print()

    print("Source folder:")

    print(source_path)

    print()

    print("Output folder:")

    print(output_path)

    print()

    print(
        f"Statements found: {len(pdf_files)}"
    )

    processed = []

    skipped = []

    errors = []

    for pdf_file in pdf_files:

        account_number = extract_account_number(
            pdf_file.name
        )

        if not account_number:

            print(
                f"\nSKIPPED - Invalid filename:"
                f" {pdf_file.name}"
            )

            skipped.append(
                pdf_file.name
            )

            continue

        output_file = (
            output_path /
            f"{account_number}.pdf"
        )

        # Don't overwrite existing files
        if output_file.exists():

            print(
                f"\nSKIPPED - Already exists:"
                f" {output_file.name}"
            )

            skipped.append(
                f"{pdf_file.name} -> already exists"
            )

            continue

        try:

            success = print_one_pdf(
                pdf_file,
                output_file
            )

            if success:

                print(
                    f"SUCCESS: {output_file.name}"
                )

                processed.append(
                    output_file.name
                )

            else:

                print(
                    f"ERROR: Output file was not created:"
                    f" {output_file.name}"
                )

                errors.append(
                    pdf_file.name
                )

        except Exception as e:

            print(
                f"ERROR processing "
                f"{pdf_file.name}: {e}"
            )

            errors.append(
                pdf_file.name
            )

    print()

    print("=" * 60)

    print("PROCESSING COMPLETE")

    print("=" * 60)

    print(
        f"Total statements: {len(pdf_files)}"
    )

    print(
        f"Processed:        {len(processed)}"
    )

    print(
        f"Skipped:          {len(skipped)}"
    )

    print(
        f"Errors:           {len(errors)}"
    )

    if skipped:

        print()

        print("SKIPPED:")

        for item in skipped:

            print(
                f"  {item}"
            )

    if errors:

        print()

        print("ERRORS:")

        for item in errors:

            print(
                f"  {item}"
            )

    messagebox.showinfo(
        "Bank Statement Printer",

        f"Processing complete!\n\n"

        f"Total statements: {len(pdf_files)}\n"

        f"Processed: {len(processed)}\n"

        f"Skipped: {len(skipped)}\n"

        f"Errors: {len(errors)}"
    )


if __name__ == "__main__":
    main()