"""Streamlit Web Dashboard & CLI for Tip & Bill Splitter."""

import sys
import argparse
from calculator import calculate_tip_and_split, parse_split_weights


def run_cli():
    """CLI mode for calculating tip and split."""
    parser = argparse.ArgumentParser(description="Calculate tip and split bill among friends.")
    parser.add_argument("--bill", type=float, help="Original bill amount (e.g. 120.50)")
    parser.add_argument("--tip", type=float, default=15.0, help="Tip percentage (e.g. 15)")
    parser.add_argument("--tax", type=float, default=5.0, help="Tax percentage (e.g. 5)")
    parser.add_argument("--people", type=int, default=1, help="Number of people sharing bill")
    parser.add_argument(
        "--shares",
        help="Optional relative split weights, one per person (e.g. 2,1,1)",
    )

    args = parser.parse_args()

    try:
        if args.bill is not None:
            bill_amount, tip_pct, tax_pct, people, share_text = (
                args.bill,
                args.tip,
                args.tax,
                args.people,
                args.shares or "",
            )
        else:
            print("--- Tip & Bill Splitter Calculator CLI ---")
            bill_amount = float(input("Enter bill amount ($): "))
            tip_pct = float(input("Enter tip percentage (%): ") or "15")
            tax_pct = float(input("Enter tax percentage (%): ") or "0")
            people = int(input("Enter number of people splitting: ") or "1")
            share_text = input(
                "Optional relative shares (comma-separated, blank for equal): "
            ).strip()

        split_weights = parse_split_weights(share_text, people)
        res = calculate_tip_and_split(
            bill_amount, tip_pct, tax_pct, people, split_weights=split_weights
        )
        print("\n--- Summary Breakdown ---")
        print(f"Original Bill: ${res['original_bill']:.2f}")
        print(f"Tax ({res['tax_percentage']}%): ${res['tax_amount']:.2f}")
        print(f"Tip ({res['tip_percentage']}%): ${res['tip_amount']:.2f}")
        print(f"Total Bill: ${res['total_bill']:.2f}")
        print(f"\nPer Person ({res['num_people']} people): ${res['per_person_total']:.2f}")
        print("Individual shares (adjusted to sum exactly):")
        for index, share in enumerate(res["per_person_shares"], start=1):
            print(f"  Person {index}: ${share:.2f}")
    except ValueError as err:
        print(f"Error: {err}")


def run_streamlit():
    """Streamlit Web Dashboard interface."""
    import streamlit as st

    st.set_page_config(page_title="Smart Tip & Bill Splitter", page_icon="💵", layout="centered")

    st.title("💵 Smart Tip & Bill Splitter")
    st.write("A beginner-friendly Python web app built with **Streamlit** to easily calculate restaurant tips, taxes, and split bills among friends.")

    st.markdown("---")
    st.subheader("⚙️ Bill Details")

    col1, col2 = st.columns(2)
    with col1:
        bill_amount = st.number_input("Bill Subtotal ($):", min_value=0.0, value=75.0, step=5.0, format="%.2f")
        tip_pct = st.slider("Tip Percentage (%):", 0.0, 30.0, 15.0, 1.0)
    with col2:
        tax_pct = st.number_input("Tax Percentage (%):", min_value=0.0, value=5.0, step=0.5, format="%.1f")
        people = st.number_input("Number of People:", min_value=1, value=3, step=1)

    custom_split = st.checkbox("Use a custom split for each person")
    share_text = ""
    if custom_split:
        share_text = st.text_input(
            "Relative shares, in person order",
            placeholder="2, 1, 1",
            help="Weights are proportional; 2, 1, 1 means 50%, 25%, and 25%.",
        )

    if st.button("Calculate Split", type="primary") or bill_amount > 0:
        try:
            split_weights = parse_split_weights(share_text, int(people))
            if custom_split and split_weights is None:
                raise ValueError("Enter one relative share weight for each person.")
            res = calculate_tip_and_split(
                bill_amount,
                tip_pct,
                tax_pct,
                int(people),
                split_weights=split_weights,
            )
        except ValueError as error:
            st.error(str(error))
            return

        st.markdown("### 📊 Payment Summary")

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Bill", f"${res['total_bill']:.2f}")
        m2.metric("Total Tip", f"${res['tip_amount']:.2f}")
        m3.metric("Average Share", f"${res['per_person_total']:.2f}")

        st.markdown("---")
        st.subheader("📋 Itemized Breakdown")
        st.write(f"• **Original Subtotal:** ${res['original_bill']:.2f}")
        st.write(f"• **Tax ({res['tax_percentage']}%):** ${res['tax_amount']:.2f}")
        st.write(f"• **Tip ({res['tip_percentage']}%):** ${res['tip_amount']:.2f}")
        st.write(f"• **Average per person ({res['num_people']} people):** ${res['per_person_total']:.2f}")
        st.caption("Individual shares may differ by one cent to make the split add up exactly.")
        st.write("**Individual shares:** " + ", ".join(f"${share:.2f}" for share in res["per_person_shares"]))
        if custom_split:
            st.caption(
                "Custom split proportions: "
                + ", ".join(f"{share:.1f}%" for share in res["split_percentages"])
            )


if __name__ == "__main__":
    if "streamlit" in sys.modules:
        run_streamlit()
    else:
        run_cli()
