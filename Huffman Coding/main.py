# Import heapq to manage the priority queue.
import heapq  

# Define the structure of each Huffman tree node.
class Node:
    def __init__(self, char, freq):
        self.char = char      # Store the character.
        self.freq = freq      # Store the character's frequency.
        self.left = None      # Store the left child.
        self.right = None     # Store the right child.
        
# Store each character and its frequency.
frequencies = {
    "a": 2,
    "b": 4,
    "c": 8,
    "d": 16,
    "e": 16
}

heap = []  # Create an empty priority queue.

# Create a node for each character and add it to the queue.
for index, (char, freq) in enumerate(frequencies.items()):
    node = Node(char, freq)
    heapq.heappush(heap, (freq, index, node))

# Build the Huffman tree by combining the smallest frequencies.
while len(heap) > 1:
    freq1, index1, left = heapq.heappop(heap)
    freq2, index2, right = heapq.heappop(heap)

    merged = Node(None, freq1 + freq2)
    merged.left = left
    merged.right = right

    heapq.heappush(heap, (merged.freq, min(index1, index2), merged))
    
root = heap[0][2]  # Get the root node of the Huffman tree.

# Generate binary codes for each character.
def generate_codes(node, code, codes):
    if node is None:
        return

    if node.char is not None:
        codes[node.char] = code
        return

    generate_codes(node.left, code + "0", codes)
    generate_codes(node.right, code + "1", codes)

huffman_codes = {}

generate_codes(root, "", huffman_codes)

# Display the generated Huffman codes.
for char, code in huffman_codes.items():
    print(char, ":", code)

total_bits = 0

# Calculate the total number of bits required.
for char, code in huffman_codes.items():
    bits = frequencies[char] * len(code)
    total_bits += bits

    print(char, ":", bits, "bits")

print("Total Encoded Length:", total_bits, "bits")


# Appendix C: Huffman Coding
# The program implements Huffman Coding using a binary tree and a priority queue managed by Python's heapq module. Each character is assigned a frequency and stored as a node in the priority queue. The algorithm repeatedly removes the two nodes with the smallest frequencies, combines them into a new parent node and reinserts the result until a single Huffman tree is formed. A recursive function generates binary codes by assigning 0 to left branches and 1 to right branches. Finally, the program calculates the total number of bits required to encode the characters.