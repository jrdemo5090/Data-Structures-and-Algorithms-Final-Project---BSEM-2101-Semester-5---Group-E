# Tower of Hanoi Mathematical Move Calculator


def calculate_moves(n):

    # Apply the Tower of Hanoi formula
    total_moves = (2 ** n) - 1

    return total_moves


# Main program
def main():

    print("=" * 50)
    print("       TOWER OF HANOI MOVE CALCULATOR")
    print("=" * 50)

    print("\nCalculate the minimum number of moves")
    print("required to solve the Tower of Hanoi puzzle.\n")

    # Get the number of disks
    while True:

        try:

            n = int(input("Enter the number of disks: "))

            if n < 1:
                print("Error: Enter at least 1 disk.")
                continue

            break

        except ValueError:
            print("Invalid input! Please enter a whole number.")

    # Calculate the minimum number of moves
    total_moves = calculate_moves(n)

    # Display the result
    print("\n" + "=" * 50)
    print("              CALCULATION RESULT")
    print("=" * 50)

    print(f"\nNumber of Disks: {n}")

    print("\nFormula:")
    print("T(n) = 2^n - 1")

    print("\nCalculation:")
    print(f"T({n}) = 2^{n} - 1")
    print(f"T({n}) = {2 ** n} - 1")

    print("\nMinimum Number of Moves:")
    print(f"{total_moves:,} moves")

    print("\n" + "=" * 50)


# Run the program
if __name__ == "__main__":
    main()