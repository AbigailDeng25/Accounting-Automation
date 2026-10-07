from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import re

from pypdf import PdfWriter, PdfReader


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
    Extract the account number from:

    Reconciliation Detail - 100001 Cash - EREID LP.pdf

    Returns:

    100001
    """

    pattern = (
        r"^Reconciliation Detail - "
        r"(\d+)"
    )

    match = re.match(
        pattern,
        filename,
        re.IGNORECASE
    )

    if match:
        return match.group(1)

    return None


def find_bank_statement(
    bank_statement_folder,
    account_number
):
    """
    Find a bank statement PDF whose filename
    contains the account number.
    """

    matches = []

    for file in bank_statement_folder.iterdir():

        if not file.is_file():
            continue

        if file.suffix.lower() != ".pdf":
            continue

        if account_number in file.stem:
            matches.append(file)

    return matches


def combine_pdfs(
    reconciliation_folder,
    bank_statement_folder,
    output_folder
):

    print("=" * 60)
    print("RECONCILIATION PDF COMBINER")
    print("=" * 60)

    print()
    print("Reconciliation Details folder:")
    print(reconciliation_folder)

    print()
    print("Bank Statements folder:")
    print(bank_statement_folder)

    print()
    print("Output folder:")
    print(output_folder)

    # Make sure output folder exists
    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    # ----------------------------------------
    # Find reconciliation files
    # ----------------------------------------

    reconciliation_files = sorted(
        [
            file
            for file in reconciliation_folder.iterdir()
            if file.is_file()
            and file.name.lower().startswith(
                "reconciliation detail - "
            )
            and file.suffix.lower() == ".pdf"
        ]
    )

    print()
    print(
        f"Reconciliation files found: "
        f"{len(reconciliation_files)}"
    )

    if not reconciliation_files:

        messagebox.showwarning(
            "No Files Found",
            "No Reconciliation Detail PDF files "
            "were found."
        )

        return

    combined = []
    skipped = []
    errors = []

    # ----------------------------------------
    # Process each reconciliation
    # ----------------------------------------

    for reconciliation_file in reconciliation_files:

        print()
        print("-" * 60)

        print(
            f"Reconciliation:"
        )

        print(
            reconciliation_file.name
        )

        # ------------------------------------
        # Extract account number
        # ------------------------------------

        account_number = extract_account_number(
            reconciliation_file.name
        )

        if not account_number:

            print(
                "SKIPPED - Could not extract "
                "account number"
            )

            skipped.append(
                reconciliation_file.name
            )

            continue

        print()
        print(
            f"Account number: {account_number}"
        )

        # ------------------------------------
        # Find matching bank statement
        # ------------------------------------

        bank_matches = find_bank_statement(
            bank_statement_folder,
            account_number
        )

        if not bank_matches:

            print()
            print(
                "SKIPPED - No bank statement found "
                f"for account {account_number}"
            )

            skipped.append(
                reconciliation_file.name
            )

            continue

        # ------------------------------------
        # Check for multiple matches
        # ------------------------------------

        if len(bank_matches) > 1:

            print()
            print(
                "SKIPPED - Multiple bank statements "
                "found:"
            )

            for match in bank_matches:

                print(
                    f"  {match.name}"
                )

            skipped.append(
                reconciliation_file.name
            )

            continue

        bank_statement_file = bank_matches[0]

        print()
        print(
            "Matching bank statement:"
        )

        print(
            bank_statement_file.name
        )

        # ------------------------------------
        # Output file
        # ------------------------------------

        output_file = (
            output_folder /
            reconciliation_file.name
        )

        print()
        print(
            "Output file:"
        )

        print(
            output_file
        )

        # ------------------------------------
        # Don't overwrite existing output
        # ------------------------------------

        if output_file.exists():

            print()
            print(
                "SKIPPED - Output file already exists"
            )

            skipped.append(
                f"{reconciliation_file.name} "
                f"(output already exists)"
            )

            continue

        # ------------------------------------
        # Combine PDFs
        # ------------------------------------

        try:

            writer = PdfWriter()

            # --------------------------------
            # Reconciliation Detail FIRST
            # --------------------------------

            print()
            print(
                "Adding Reconciliation Detail..."
            )

            reconciliation_reader = PdfReader(
                str(reconciliation_file)
            )

            reconciliation_pages = len(
                reconciliation_reader.pages
            )

            print(
                f"Pages: {reconciliation_pages}"
            )

            for page in reconciliation_reader.pages:

                writer.add_page(page)

            # --------------------------------
            # Bank Statement SECOND
            # --------------------------------

            print()
            print(
                "Adding Bank Statement..."
            )

            bank_reader = PdfReader(
                str(bank_statement_file)
            )

            bank_pages = len(
                bank_reader.pages
            )

            print(
                f"Pages: {bank_pages}"
            )

            for page in bank_reader.pages:

                writer.add_page(page)

            # --------------------------------
            # Write output
            # --------------------------------

            print()
            print(
                "Writing combined PDF..."
            )

            with open(
                output_file,
                "wb"
            ) as output:

                writer.write(output)

            # --------------------------------
            # Verify output
            # --------------------------------

            if not output_file.exists():

                print(
                    "ERROR - Output file was not created"
                )

                errors.append(
                    reconciliation_file.name
                )

                continue

            file_size = (
                output_file.stat().st_size
            )

            print(
                f"Output size: {file_size:,} bytes"
            )

            if file_size == 0:

                print(
                    "ERROR - Output file is empty"
                )

                errors.append(
                    reconciliation_file.name
                )

                continue

            # Verify PDF
            test_reader = PdfReader(
                str(output_file)
            )

            total_pages = len(
                test_reader.pages
            )

            print(
                f"Verified total pages: "
                f"{total_pages}"
            )

            print()
            print(
                "SUCCESS"
            )

            combined.append(
                output_file.name
            )

        except Exception as e:

            print()
            print(
                f"ERROR: {e}"
            )

            errors.append(
                reconciliation_file.name
            )

    # ----------------------------------------
    # Summary
    # ----------------------------------------

    print()
    print("=" * 60)
    print("COMBINING COMPLETE")
    print("=" * 60)

    print(
        f"Reconciliation files: "
        f"{len(reconciliation_files)}"
    )

    print(
        f"Combined:             "
        f"{len(combined)}"
    )

    print(
        f"Skipped:              "
        f"{len(skipped)}"
    )

    print(
        f"Errors:               "
        f"{len(errors)}"
    )

    print()
    print(
        "Output folder:"
    )

    print(
        output_folder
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
        "PDF Combining Complete",

        f"PDF combining complete!\n\n"
        f"Reconciliation files: "
        f"{len(reconciliation_files)}\n"
        f"Combined: {len(combined)}\n"
        f"Skipped: {len(skipped)}\n"
        f"Errors: {len(errors)}\n\n"
        f"Output folder:\n"
        f"{output_folder}"
    )


def main():

    # ----------------------------------------
    # Select Reconciliation Details folder
    # ----------------------------------------

    reconciliation_folder = select_folder(
        "Select Reconciliation Details Folder"
    )

    if not reconciliation_folder:

        print(
            "No Reconciliation Details folder selected."
        )

        return

    # ----------------------------------------
    # Select Bank Statements folder
    # ----------------------------------------

    bank_statement_folder = select_folder(
        "Select Bank Statements Folder"
    )

    if not bank_statement_folder:

        print(
            "No Bank Statements folder selected."
        )

        return

    # ----------------------------------------
    # Select Output folder
    # ----------------------------------------

    output_folder = select_folder(
        "Select Output Folder"
    )

    if not output_folder:

        print(
            "No Output folder selected."
        )

        return

    reconciliation_path = Path(
        reconciliation_folder
    )

    bank_statement_path = Path(
        bank_statement_folder
    )

    output_path = Path(
        output_folder
    )

    # ----------------------------------------
    # Run
    # ----------------------------------------

    combine_pdfs(
        reconciliation_path,
        bank_statement_path,
        output_path
    )


if __name__ == "__main__":
    main()

