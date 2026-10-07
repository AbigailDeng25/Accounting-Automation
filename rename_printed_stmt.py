
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd

def select_folder(title):
    root = tk.Tk()
    root.withdraw()

    folder = filedialog.askdirectory(
        title=title
    )

    root.destroy()

    return folder

def select_excel_file():
    root = tk.Tk()
    root.withdraw()

    file = filedialog.askopenfilename(
        title="Select Bank Account List",
        filetypes=[
            ("Excel files", "*.xlsx"),
            ("All files", "*.*")
        ]
    )

    root.destroy()

    return file
    
def rename_files(output_path, master_file):

    print("=" * 60)
    print("BANK STATEMENT RENAMER")
    print("=" * 60)

    print()
    print(f"PDF folder:")
    print(output_path)

    print()
    print(f"Master file:")
    print(master_file)

    # ----------------------------------------
    # Read Excel
    # ----------------------------------------

    try:

        account_df = pd.read_excel(
            master_file
        )

    except Exception as e:

        messagebox.showerror(
            "Excel Error",
            f"Could not read the Excel file:\n\n{e}"
        )

        return

    # ----------------------------------------
    # Check columns
    # ----------------------------------------

    required_columns = [
        "Account No.",
        "Bank Account No.",
        "Account"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in account_df.columns
    ]

    if missing_columns:

        messagebox.showerror(
            "Invalid Excel File",
            "The following columns are missing:\n\n"
            + "\n".join(missing_columns)
        )

        return

    # ----------------------------------------
    # Clean account numbers
    # ----------------------------------------

    account_df["Bank Account No."] = (
        account_df["Bank Account No."]
        .astype(str)
        .str.strip()
        .str.replace(
            r"\.0$",
            "",
            regex=True
        )
    )

    # ----------------------------------------
    # Create lookup dictionary
    # ----------------------------------------

    account_lookup = {}

    for _, row in account_df.iterrows():

        bank_account = str(
            row["Bank Account No."]
        ).strip()

        account_no = str(
            row["Account No."]
        ).strip()

        account_name = str(
            row["Account"]
        ).strip()

        account_lookup[bank_account] = {
            "account_no": account_no,
            "account_name": account_name
        }

    # ----------------------------------------
    # Find printed PDFs
    # ----------------------------------------

    pdf_files = sorted(
        output_path.glob("*.pdf")
    )

    print()
    print(
        f"PDF files found: {len(pdf_files)}"
    )

    renamed = []
    skipped = []
    errors = []

    # ----------------------------------------
    # Process each PDF
    # ----------------------------------------

    for pdf_file in pdf_files:

        bank_account = pdf_file.stem.strip()

        print()
        print("-" * 60)

        print(
            f"File: {pdf_file.name}"
        )

        # ------------------------------------
        # Check bank account exists in Excel
        # ------------------------------------

        if bank_account not in account_lookup:

            print(
                "SKIPPED - Bank account not found "
                "in master list"
            )

            skipped.append(
                pdf_file.name
            )

            continue

        account_info = account_lookup[
            bank_account
        ]

        account_no = account_info[
            "account_no"
        ]

        account_name = account_info[
            "account_name"
        ]

        # ------------------------------------
        # Create new filename
        # ------------------------------------

        new_filename = (
            f"{account_no} - "
            f"{account_name}.pdf"
        )

        new_file = (
            output_path /
            new_filename
        )

        print(
            f"New name: {new_filename}"
        )

        # ------------------------------------
        # Don't overwrite existing file
        # ------------------------------------

        if new_file.exists():

            print(
                "SKIPPED - New filename already exists"
            )

            skipped.append(
                f"{pdf_file.name} -> "
                f"{new_filename}"
            )

            continue

        # ------------------------------------
        # Rename
        # ------------------------------------

        try:

            pdf_file.rename(
                new_file
            )

            print(
                "SUCCESS"
            )

            renamed.append(
                new_filename
            )

        except Exception as e:

            print(
                f"ERROR: {e}"
            )

            errors.append(
                pdf_file.name
            )

    # ----------------------------------------
    # Summary
    # ----------------------------------------

    print()
    print("=" * 60)
    print("RENAMING COMPLETE")
    print("=" * 60)

    print(
        f"PDF files found: {len(pdf_files)}"
    )

    print(
        f"Renamed:         {len(renamed)}"
    )

    print(
        f"Skipped:         {len(skipped)}"
    )

    print(
        f"Errors:          {len(errors)}"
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
        "Bank Statement Renamer",

        f"Renaming complete!\n\n"
        f"PDF files found: {len(pdf_files)}\n"
        f"Renamed: {len(renamed)}\n"
        f"Skipped: {len(skipped)}\n"
        f"Errors: {len(errors)}"
    )


def main():

    # ----------------------------------------
    # Select PDF folder
    # ----------------------------------------

    output_folder = select_folder(
        "Select Folder Containing Printed PDFs"
    )

    if not output_folder:

        print(
            "No PDF folder selected."
        )

        return

    # ----------------------------------------
    # Select Excel master list
    # ----------------------------------------

    master_file = select_excel_file()

    if not master_file:

        print(
            "No Excel file selected."
        )

        return

    output_path = Path(
        output_folder
    )

    master_path = Path(
        master_file
    )

    # ----------------------------------------
    # Run renaming
    # ----------------------------------------

    rename_files(
        output_path,
        master_path
    )


if __name__ == "__main__":
    main()