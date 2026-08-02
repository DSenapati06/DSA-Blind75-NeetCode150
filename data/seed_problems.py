"""
seed_problems.py
-----------------
Generates data/problems.json — the master metadata list for
Blind 75 + NeetCode 150 problems.

Run once with: python data/seed_problems.py
(Already generated for you — re-run only if you want to regenerate from scratch.)

Each problem record contains ONLY metadata (title, number, url, category,
difficulty, list tags). No copyrighted problem statements are stored —
just titles and official LeetCode links, per LeetCode's terms.
"""
import json
import os

# (title, leetcode_number_or_None, category, difficulty, in_blind75)
# leetcode_number is the official LeetCode problem number where the
# problem lives on LeetCode. Some NeetCode problems originate on LintCode
# (no public LeetCode number) — number is left as None and the url points
# to the closest official/equivalent LeetCode page where available.

RAW = [
    # category, difficulty, blind75?, title, leetcode_number
    ("Arrays & Hashing", "Easy", True, "Contains Duplicate", 217),
    ("Arrays & Hashing", "Easy", True, "Valid Anagram", 242),
    ("Arrays & Hashing", "Easy", True, "Two Sum", 1),
    ("Arrays & Hashing", "Medium", True, "Group Anagrams", 49),
    ("Arrays & Hashing", "Medium", True, "Top K Frequent Elements", 347),
    ("Arrays & Hashing", "Medium", True, "Encode and Decode Strings", 271),
    ("Arrays & Hashing", "Medium", True, "Product of Array Except Self", 238),
    ("Arrays & Hashing", "Medium", False, "Valid Sudoku", 36),
    ("Arrays & Hashing", "Medium", True, "Longest Consecutive Sequence", 128),

    ("Two Pointers", "Easy", True, "Valid Palindrome", 125),
    ("Two Pointers", "Medium", False, "Two Sum II - Input Array Is Sorted", 167),
    ("Two Pointers", "Medium", True, "3Sum", 15),
    ("Two Pointers", "Medium", True, "Container With Most Water", 11),
    ("Two Pointers", "Hard", False, "Trapping Rain Water", 42),

    ("Sliding Window", "Easy", True, "Best Time to Buy and Sell Stock", 121),
    ("Sliding Window", "Medium", True, "Longest Substring Without Repeating Characters", 3),
    ("Sliding Window", "Medium", True, "Longest Repeating Character Replacement", 424),
    ("Sliding Window", "Medium", False, "Permutation in String", 567),
    ("Sliding Window", "Hard", True, "Minimum Window Substring", 76),
    ("Sliding Window", "Hard", False, "Sliding Window Maximum", 239),

    ("Stack", "Easy", True, "Valid Parentheses", 20),
    ("Stack", "Medium", False, "Min Stack", 155),
    ("Stack", "Medium", False, "Evaluate Reverse Polish Notation", 150),
    ("Stack", "Medium", False, "Generate Parentheses", 22),
    ("Stack", "Medium", False, "Daily Temperatures", 739),
    ("Stack", "Medium", False, "Car Fleet", 853),
    ("Stack", "Hard", False, "Largest Rectangle in Histogram", 84),

    ("Binary Search", "Easy", False, "Binary Search", 704),
    ("Binary Search", "Medium", False, "Search a 2D Matrix", 74),
    ("Binary Search", "Medium", False, "Koko Eating Bananas", 875),
    ("Binary Search", "Medium", True, "Find Minimum in Rotated Sorted Array", 153),
    ("Binary Search", "Medium", True, "Search in Rotated Sorted Array", 33),
    ("Binary Search", "Medium", False, "Time Based Key-Value Store", 981),
    ("Binary Search", "Hard", False, "Median of Two Sorted Arrays", 4),

    ("Linked List", "Easy", True, "Reverse Linked List", 206),
    ("Linked List", "Easy", True, "Merge Two Sorted Lists", 21),
    ("Linked List", "Medium", True, "Reorder List", 143),
    ("Linked List", "Medium", True, "Remove Nth Node From End of List", 19),
    ("Linked List", "Medium", False, "Copy List with Random Pointer", 138),
    ("Linked List", "Medium", False, "Add Two Numbers", 2),
    ("Linked List", "Easy", True, "Linked List Cycle", 141),
    ("Linked List", "Medium", False, "Find the Duplicate Number", 287),
    ("Linked List", "Medium", False, "LRU Cache", 146),
    ("Linked List", "Hard", True, "Merge k Sorted Lists", 23),
    ("Linked List", "Hard", False, "Reverse Nodes in k-Group", 25),

    ("Trees", "Easy", True, "Invert Binary Tree", 226),
    ("Trees", "Easy", True, "Maximum Depth of Binary Tree", 104),
    ("Trees", "Easy", False, "Diameter of Binary Tree", 543),
    ("Trees", "Easy", False, "Balanced Binary Tree", 110),
    ("Trees", "Easy", True, "Same Tree", 100),
    ("Trees", "Easy", True, "Subtree of Another Tree", 572),
    ("Trees", "Medium", True, "Lowest Common Ancestor of a Binary Search Tree", 235),
    ("Trees", "Medium", True, "Binary Tree Level Order Traversal", 102),
    ("Trees", "Medium", False, "Binary Tree Right Side View", 199),
    ("Trees", "Medium", False, "Count Good Nodes in Binary Tree", 1448),
    ("Trees", "Medium", True, "Validate Binary Search Tree", 98),
    ("Trees", "Medium", True, "Kth Smallest Element in a BST", 230),
    ("Trees", "Medium", True, "Construct Binary Tree from Preorder and Inorder Traversal", 105),
    ("Trees", "Hard", True, "Binary Tree Maximum Path Sum", 124),
    ("Trees", "Hard", True, "Serialize and Deserialize Binary Tree", 297),

    ("Tries", "Medium", True, "Implement Trie (Prefix Tree)", 208),
    ("Tries", "Medium", True, "Design Add and Search Words Data Structure", 211),
    ("Tries", "Hard", True, "Word Search II", 212),

    ("Heap / Priority Queue", "Easy", False, "Kth Largest Element in a Stream", 703),
    ("Heap / Priority Queue", "Easy", False, "Last Stone Weight", 1046),
    ("Heap / Priority Queue", "Medium", False, "K Closest Points to Origin", 973),
    ("Heap / Priority Queue", "Medium", False, "Kth Largest Element in an Array", 215),
    ("Heap / Priority Queue", "Medium", False, "Task Scheduler", 621),
    ("Heap / Priority Queue", "Medium", False, "Design Twitter", 355),
    ("Heap / Priority Queue", "Hard", True, "Find Median from Data Stream", 295),

    ("Backtracking", "Medium", False, "Subsets", 78),
    ("Backtracking", "Medium", True, "Combination Sum", 39),
    ("Backtracking", "Medium", False, "Permutations", 46),
    ("Backtracking", "Medium", False, "Subsets II", 90),
    ("Backtracking", "Medium", False, "Combination Sum II", 40),
    ("Backtracking", "Medium", True, "Word Search", 79),
    ("Backtracking", "Medium", False, "Palindrome Partitioning", 131),
    ("Backtracking", "Medium", False, "Letter Combinations of a Phone Number", 17),
    ("Backtracking", "Hard", False, "N-Queens", 51),

    ("Graphs", "Medium", True, "Number of Islands", 200),
    ("Graphs", "Medium", True, "Clone Graph", 133),
    ("Graphs", "Medium", False, "Max Area of Island", 695),
    ("Graphs", "Medium", True, "Pacific Atlantic Water Flow", 417),
    ("Graphs", "Medium", False, "Surrounded Regions", 130),
    ("Graphs", "Medium", False, "Rotting Oranges", 994),
    ("Graphs", "Medium", False, "Walls and Gates", None),
    ("Graphs", "Medium", True, "Course Schedule", 207),
    ("Graphs", "Medium", False, "Course Schedule II", 210),
    ("Graphs", "Medium", False, "Redundant Connection", 684),
    ("Graphs", "Medium", True, "Number of Connected Components in an Undirected Graph", None),
    ("Graphs", "Medium", True, "Graph Valid Tree", None),
    ("Graphs", "Hard", False, "Word Ladder", 127),

    ("Advanced Graphs", "Hard", False, "Reconstruct Itinerary", 332),
    ("Advanced Graphs", "Medium", False, "Min Cost to Connect All Points", 1584),
    ("Advanced Graphs", "Medium", False, "Network Delay Time", 743),
    ("Advanced Graphs", "Hard", False, "Swim in Rising Water", 778),
    ("Advanced Graphs", "Hard", True, "Alien Dictionary", None),
    ("Advanced Graphs", "Medium", False, "Cheapest Flights Within K Stops", 787),

    ("1-D Dynamic Programming", "Easy", True, "Climbing Stairs", 70),
    ("1-D Dynamic Programming", "Easy", False, "Min Cost Climbing Stairs", 746),
    ("1-D Dynamic Programming", "Medium", True, "House Robber", 198),
    ("1-D Dynamic Programming", "Medium", True, "House Robber II", 213),
    ("1-D Dynamic Programming", "Medium", True, "Longest Palindromic Substring", 5),
    ("1-D Dynamic Programming", "Medium", True, "Palindromic Substrings", 647),
    ("1-D Dynamic Programming", "Medium", True, "Decode Ways", 91),
    ("1-D Dynamic Programming", "Medium", True, "Coin Change", 322),
    ("1-D Dynamic Programming", "Medium", True, "Maximum Product Subarray", 152),
    ("1-D Dynamic Programming", "Medium", True, "Word Break", 139),
    ("1-D Dynamic Programming", "Medium", True, "Longest Increasing Subsequence", 300),
    ("1-D Dynamic Programming", "Medium", False, "Partition Equal Subset Sum", 416),

    ("2-D Dynamic Programming", "Medium", True, "Unique Paths", 62),
    ("2-D Dynamic Programming", "Medium", True, "Longest Common Subsequence", 1143),
    ("2-D Dynamic Programming", "Medium", False, "Best Time to Buy and Sell Stock with Cooldown", 309),
    ("2-D Dynamic Programming", "Medium", False, "Coin Change II", 518),
    ("2-D Dynamic Programming", "Medium", False, "Target Sum", 494),
    ("2-D Dynamic Programming", "Hard", False, "Interleaving String", 97),
    ("2-D Dynamic Programming", "Hard", False, "Longest Increasing Path in a Matrix", 329),
    ("2-D Dynamic Programming", "Hard", False, "Distinct Subsequences", 115),
    ("2-D Dynamic Programming", "Medium", False, "Edit Distance", 72),
    ("2-D Dynamic Programming", "Hard", False, "Burst Balloons", 312),
    ("2-D Dynamic Programming", "Hard", False, "Regular Expression Matching", 10),

    ("Greedy", "Medium", True, "Maximum Subarray", 53),
    ("Greedy", "Medium", True, "Jump Game", 55),
    ("Greedy", "Medium", False, "Jump Game II", 45),
    ("Greedy", "Medium", False, "Gas Station", 134),
    ("Greedy", "Medium", False, "Hand of Straights", 846),
    ("Greedy", "Medium", False, "Merge Triplets to Form Target Triplet", 1899),
    ("Greedy", "Medium", False, "Partition Labels", 763),
    ("Greedy", "Medium", False, "Valid Parenthesis String", 678),

    ("Intervals", "Medium", True, "Insert Interval", 57),
    ("Intervals", "Medium", True, "Merge Intervals", 56),
    ("Intervals", "Medium", True, "Non-overlapping Intervals", 435),
    ("Intervals", "Easy", True, "Meeting Rooms", None),
    ("Intervals", "Medium", True, "Meeting Rooms II", None),
    ("Intervals", "Hard", False, "Minimum Interval to Include Each Query", 1851),

    ("Math & Geometry", "Medium", True, "Rotate Image", 48),
    ("Math & Geometry", "Medium", True, "Spiral Matrix", 54),
    ("Math & Geometry", "Medium", True, "Set Matrix Zeroes", 73),
    ("Math & Geometry", "Easy", False, "Happy Number", 202),
    ("Math & Geometry", "Easy", False, "Plus One", 66),
    ("Math & Geometry", "Medium", False, "Pow(x, n)", 50),
    ("Math & Geometry", "Medium", False, "Multiply Strings", 43),
    ("Math & Geometry", "Medium", False, "Detect Squares", 2013),

    ("Bit Manipulation", "Easy", True, "Single Number", 136),
    ("Bit Manipulation", "Easy", True, "Number of 1 Bits", 191),
    ("Bit Manipulation", "Easy", True, "Counting Bits", 338),
    ("Bit Manipulation", "Easy", True, "Reverse Bits", 190),
    ("Bit Manipulation", "Easy", True, "Missing Number", 268),
    ("Bit Manipulation", "Medium", True, "Sum of Two Integers", 371),
]

LEETCODE_LOOKUP_SLUGS = {
    # a few titles whose slug differs from a simple auto-generated slug
    "Two Sum II - Input Array Is Sorted": "two-sum-ii-input-array-is-sorted",
    "Pow(x, n)": "powx-n",
    "Design Add and Search Words Data Structure": "design-add-and-search-words-data-structure",
}

NON_LEETCODE_URLS = {
    # Problems that live on LintCode (no official LeetCode number) —
    # pointing to the closest well-known reference used by NeetCode.
    "Walls and Gates": "https://www.lintcode.com/problem/663/",
    "Number of Connected Components in an Undirected Graph": "https://www.lintcode.com/problem/431/",
    "Graph Valid Tree": "https://www.lintcode.com/problem/178/",
    "Alien Dictionary": "https://www.lintcode.com/problem/892/",
    "Meeting Rooms": "https://www.lintcode.com/problem/920/",
    "Meeting Rooms II": "https://www.lintcode.com/problem/919/",
}


def slugify(title: str) -> str:
    if title in LEETCODE_LOOKUP_SLUGS:
        return LEETCODE_LOOKUP_SLUGS[title]
    s = title.lower()
    s = s.replace("(", "").replace(")", "").replace(",", "")
    s = s.replace("'", "")
    s = s.replace(" - ", " ").replace("-", " ")
    s = "-".join(s.split())
    return s


def build():
    problems = []
    pid = 1
    for category, difficulty, blind75, title, number in RAW:
        if title in NON_LEETCODE_URLS:
            url = NON_LEETCODE_URLS[title]
        else:
            url = f"https://leetcode.com/problems/{slugify(title)}/"

        tags = ["neetcode150"]
        if blind75:
            tags.append("blind75")

        problems.append({
            "id": pid,
            "title": title,
            "leetcode_number": number,
            "url": url,
            "category": category,
            "difficulty": difficulty,
            "tags": tags,
        })
        pid += 1

    return problems


if __name__ == "__main__":
    problems = build()
    out_path = os.path.join(os.path.dirname(__file__), "problems.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(problems, f, indent=2)
    print(f"Wrote {len(problems)} problems to {out_path}")
