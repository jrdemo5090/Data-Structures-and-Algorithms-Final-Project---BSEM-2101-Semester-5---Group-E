# Import deque to implement the queue for Level-order traversal.
from collections import deque

# Define the structure of each binary tree node.
class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None

# Create 31 nodes and store them in a dictionary.
nodes = {}

for i in range(1, 32):
    nodes[i] = Node(i)

# Connect each parent node to its left and right children.
for i in range(1, 16):
    nodes[i].left = nodes[2 * i]       # Connect the left child.
    nodes[i].right = nodes[2 * i + 1]  # Connect the right child.

# Set node 1 as the root of the tree.
root = nodes[1]

# Traverse the tree using Pre-order.
def preorder(node):
    if node is None:
        return

    print(node.data, end=" ")
    preorder(node.left)
    preorder(node.right)

# Traverse the tree using In-order.
def inorder(node):
    if node is None:
        return

    inorder(node.left)
    print(node.data, end=" ")
    inorder(node.right)

# Traverse the tree using Post-order.
def postorder(node):
    if node is None:
        return

    postorder(node.left)
    postorder(node.right)
    print(node.data, end=" ")

# Traverse the tree using Level-order.
def levelorder(root):
    queue = deque([root])

    while queue:
        node = queue.popleft()
        print(node.data, end=" ")

        if node.left:
            queue.append(node.left)

        if node.right:
            queue.append(node.right)

# Display the traversal menu.
while True:
    print("\n===== BINARY TREE TRAVERSAL =====")
    print("1. Pre-order")
    print("2. In-order")
    print("3. Post-order")
    print("4. Level-order")
    print("5. Exit")

    try:
        choice = int(input("Select a traversal (whole numbers only): "))
    except ValueError:
        print("Invalid input! Whole numbers only, please.")
        continue

    if 1 <= choice <= 5:
        if choice == 1:
            print("\nPre-order Traversal:")
            preorder(root)

        elif choice == 2:
            print("\nIn-order Traversal:")
            inorder(root)

        elif choice == 3:
            print("\nPost-order Traversal:")
            postorder(root)

        elif choice == 4:
            print("\nLevel-order Traversal:")
            levelorder(root)

        elif choice == 5:
            print("Exiting program...")
            break

        print()

    else:
        print("Invalid selection! Please choose between 1 and 5.")


# Appendix B: Binary Tree Traversals
# The program creates a binary tree containing 31 nodes using a Node class and stores them in a dictionary. Each node is connected to its left and right children using index calculations. It implements four traversal techniques: Pre-order, In-order and Post-order using recursion, while Level-order uses a queue implemented with deque to visit nodes level by level. A menu allows users to select a traversal technique, and the program displays the corresponding sequence.