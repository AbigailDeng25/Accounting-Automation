from pathlib import Path
import re
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd


def select_folder():
    root = tk.Tk()
    root.withdraw()

    folder = filedialog.askdirectory(
        title="Select Bank Statement Folder"
    )

    root.destroy()
    return folder


def extract_account_number(filename):
    """
    Expected filename:

    ACTSTMT_YYYYMMDD_bankaccountnumber_timestamp.pdf

    Example:
    ACTSTMT_20260930_123456789_153022.pdf

    Returns:
    123456789
    """

    pattern = r"^ACTSTMT_\d{8}_(\d+)_\d+\.pdf$"

    match = re.match(pattern, filename, re.IGNORECASE)

    if match:
        return match.group(1)

    return None


def process_folder(folder):
    folder_path = Path(folder)

    results = []

    # Keep track of how many times each account appears
    account_files = {}

    pdf_files = list(folder_path.glob("ACTSTMT_*.pdf"))

    # First pass: extract account numbers
    for pdf_file in pdf_files:

        account_number = extract_account_number(pdf_file.name)

        if account_number:

            if account_number not in account_files:
                account_files[account_number] = []

            account_files[account_number].append(pdf_file)

    # Second pass: create results
    accounts = set()
    duplicate_count = 0

    for pdf_file in pdf_files:

        account_number = extract_account_number(pdf_file.name)

        if account_number:

            accounts.add(account_number)

            # How many files have this account number?
            count = len(account_files[account_number])

            if count > 1:
                status = "DUPLICATE"
                duplicate_count += 1
            else:
                status = "Valid"

            results.append({
                "File Name": pdf_file.name,
                "Bank Account": account_number,
                "Status": status,
                "Account Statement Count": count
            })

        else:

            results.append({
                "File Name": pdf_file.name,
                "Bank Account": "",
                "Status": "INVALID FILENAME",
                "Account Statement Count": ""
            })

    return results, accounts, duplicate_count


def save_results(results, accounts, folder):
    output_file = Path(folder) / "bank_statement_account_list.xlsx"

    detail_df = pd.DataFrame(results)

    account_df = pd.DataFrame(
        sorted(accounts),
        columns=["Bank Account"]
    )

    account_df["Statement Found"] = "Yes"

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

        detail_df.to_excel(
            writer,
            sheet_name="Statement Details",
            index=False
        )

        account_df.to_excel(
            writer,
            sheet_name="Account List",
            index=False
        )

    return output_file

def main():

    print("Bank Statement Processor - V1")
    print("--------------------------------")

    folder = select_folder()

    if not folder:
        print("No folder selected.")
        return

    print("\nScanning folder:")
    print(folder)

    results, accounts, duplicate_count = process_folder(folder)

    pdf_count = len(results)
    account_count = len(accounts)

    print(f"\nPDF files found: {pdf_count}")
    print(f"Unique bank accounts: {account_count}")
    print(f"Duplicate statements: {duplicate_count}")

    print("\nBank accounts found:")

    for account in sorted(accounts):
        print(f"  {account}")

    # Show duplicates in the console
    duplicates = [
        row for row in results
        if row["Status"] == "DUPLICATE"
    ]

    if duplicates:

        print("\nDUPLICATE STATEMENTS:")

        for row in duplicates:
            print(
                f"  Account {row['Bank Account']}: "
                f"{row['File Name']}"
            )

    output_file = save_results(
        results,
        accounts,
        folder
    )

    print(f"\nExcel file created:")
    print(output_file)

    root = tk.Tk()
    root.withdraw()

    messagebox.showinfo(
        "Bank Statement Processor",
        f"Processing complete!\n\n"
        f"PDF files found: {pdf_count}\n"
        f"Unique accounts: {account_count}\n"
        f"Duplicate statements: {duplicate_count}\n\n"
        f"Excel file:\n{output_file}"
    )

    root.destroy()


if __name__ == "__main__":
    main()


