import time

# Track the current movement number
move_count = 0

# Recursive Tower of Hanoi function
def hanoi(n, source, destination, auxiliary, total_moves):

    global move_count

    # Base case: Only one disk remains
    if n == 1:

        move_count += 1

        print(
            f"Move {move_count}: "
            f"Disk 1 from {source} to {destination}"
        )

        # Delay before the next movement
        if move_count < total_moves:
            time.sleep(0.5)

    else:

        # Step 1: Move n-1 disks to the Auxiliary rod
        hanoi(
            n - 1,
            source,
            auxiliary,
            destination,
            total_moves
        )

        # Step 2: Move the largest disk to Destination
        move_count += 1

        print(
            f"Move {move_count}: "
            f"Disk {n} from {source} to {destination}"
        )

        if move_count < total_moves:
            time.sleep(0.5)

        # Step 3: Move n-1 disks from Auxiliary to Destination
        hanoi(
            n - 1,
            auxiliary,
            destination,
            source,
            total_moves
        )

# Main program
def main():

    global move_count

    print("=" * 50)
    print("       TOWER OF HANOI SOLVER")
    print("=" * 50)

    print("\nThis program solves the Tower of Hanoi puzzle")
    print("using a recursive algorithm.\n")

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

    # Calculate the total number of movements
    total_moves = (2 ** n) - 1

    # Reset movement counter
    move_count = 0

    print("\n" + "=" * 50)
    print("       TOWER OF HANOI MOVEMENTS")
    print("=" * 50)

    print(f"\nNumber of Disks: {n}")
    print(f"Total Moves Required: {total_moves}")

    print("\nStarting simulation...\n")

    # Execute the recursive algorithm
    hanoi(
        n,
        "Source",
        "Destination",
        "Auxiliary",
        total_moves
    )

    # Display completion information
    print("\n" + "=" * 50)
    print("       PUZZLE SOLVED SUCCESSFULLY!")
    print("=" * 50)

    print(f"\nNumber of Disks: {n}")
    print(f"Total Moves Completed: {move_count}")

    print("\nAll disks have been moved to the Destination rod.")


# Run the program
if __name__ == "__main__":
    main()


