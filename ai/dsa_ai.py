import random


DSA_BANK = [
    {
        "topic": "Arrays",
        "difficulty": "Easy",
        "title": "Two Sum",
        "problem_statement": "Given an array of integers and a target value, return indices of two numbers that add up to the target.",
        "example": "Input: nums = [2, 7, 11, 15], target = 9 -> Output: [0, 1]",
        "constraints": "1 <= len(nums) <= 10^4, values may be negative or positive.",
        "expected_approach": "Use a hashmap to store seen values and their indices while scanning the array.",
        "hint": "Think about checking whether the complement of the current number has already been seen.",
        "explanation": "This is a classic hash-map problem. For each number, compute the complement and check whether it exists in the map.",
    },
    {
        "topic": "Arrays",
        "difficulty": "Medium",
        "title": "Maximum Subarray",
        "problem_statement": "Given an integer array, find the contiguous subarray with the largest sum and return that sum.",
        "example": "Input: nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4] -> Output: 6",
        "constraints": "1 <= len(nums) <= 10^5.",
        "expected_approach": "Use Kadane's algorithm to track the best sum ending at each position and the global maximum.",
        "hint": "At each value, decide whether to extend the previous subarray or start a new one.",
        "explanation": "Kadane's algorithm solves this in O(n) time by maintaining the best subarray ending at the current index.",
    },
    {
        "topic": "Strings",
        "difficulty": "Easy",
        "title": "Valid Anagram",
        "problem_statement": "Given two strings, determine whether one is an anagram of the other.",
        "example": "Input: s = 'anagram', t = 'nagaram' -> Output: True",
        "constraints": "Strings lengths may vary but are generally small to moderate.",
        "expected_approach": "Count characters or sort both strings.",
        "hint": "Check whether both strings contain the same letters with the same frequency.",
        "explanation": "Anagram checks are commonly solved by using frequency maps or sorting the strings.",
    },
    {
        "topic": "Strings",
        "difficulty": "Medium",
        "title": "Longest Substring Without Repeating Characters",
        "problem_statement": "Given a string, return the length of its longest substring that contains no repeated characters.",
        "example": "Input: s = 'abcabcbb' -> Output: 3",
        "constraints": "0 <= len(s) <= 10^5.",
        "expected_approach": "Use a sliding window and track the most recent index of each character.",
        "hint": "Move the left edge forward when the current character is already inside the window.",
        "explanation": "A sliding window with last-seen indices finds the longest unique-character substring in O(n) time.",
    },
    {
        "topic": "Linked Lists",
        "difficulty": "Medium",
        "title": "Middle of the Linked List",
        "problem_statement": "Given the head of a singly linked list, return the middle node without using extra space.",
        "example": "Input: 1 -> 2 -> 3 -> 4 -> 5 -> Output: 3",
        "constraints": "The list contains at least one node.",
        "expected_approach": "Use slow and fast pointers where the fast pointer moves two nodes at a time.",
        "hint": "Try moving one pointer at half the speed of the other pointer.",
        "explanation": "A slow-fast pointer approach finds the middle efficiently in O(n) time and O(1) space.",
    },
    {
        "topic": "Linked Lists",
        "difficulty": "Easy",
        "title": "Reverse a Linked List",
        "problem_statement": "Given the head of a singly linked list, reverse the links and return the new head.",
        "example": "Input: 1 -> 2 -> 3 -> null -> Output: 3 -> 2 -> 1 -> null",
        "constraints": "The list may be empty and contains at most 10^5 nodes.",
        "expected_approach": "Iterate through the list while redirecting each next pointer to the previous node.",
        "hint": "Keep references to the previous node, current node, and next node so links are not lost.",
        "explanation": "An iterative pointer reversal takes O(n) time and O(1) extra space.",
    },
    {
        "topic": "Trees",
        "difficulty": "Medium",
        "title": "Maximum Depth of Binary Tree",
        "problem_statement": "Given a binary tree, return its maximum depth.",
        "example": "Input: root = [3,9,20,null,null,15,7] -> Output: 3",
        "constraints": "The number of nodes is between 0 and 10^4.",
        "expected_approach": "Use recursive or iterative DFS/BFS to compute the deepest level.",
        "hint": "The maximum depth depends on the taller subtree.",
        "explanation": "Depth is computed as 1 + max(left_depth, right_depth) at each node.",
    },
    {
        "topic": "Trees",
        "difficulty": "Medium",
        "title": "Binary Tree Level Order Traversal",
        "problem_statement": "Return the values of a binary tree grouped by their depth, from left to right.",
        "example": "Input: root = [3,9,20,null,null,15,7] -> Output: [[3],[9,20],[15,7]]",
        "constraints": "The number of nodes is between 0 and 2000.",
        "expected_approach": "Use breadth-first search with a queue and process the queue one level at a time.",
        "hint": "Capture the queue size before processing each level.",
        "explanation": "A queue-based traversal visits each node once and groups nodes by depth in O(n) time.",
    },
    {
        "topic": "Hash Tables",
        "difficulty": "Easy",
        "title": "First Unique Character",
        "problem_statement": "Given a string, return the index of its first non-repeating character, or -1 if none exists.",
        "example": "Input: s = 'leetcode' -> Output: 0",
        "constraints": "1 <= len(s) <= 10^5.",
        "expected_approach": "Count each character, then scan the string again to find the first count of one.",
        "hint": "A frequency table lets you separate counting from finding the first unique character.",
        "explanation": "Two linear passes using a hash table provide O(n) time and O(k) space, where k is the alphabet size.",
    },
    {
        "topic": "Hash Tables",
        "difficulty": "Medium",
        "title": "Group Anagrams",
        "problem_statement": "Group a list of strings so that each group contains words that are anagrams of one another.",
        "example": "Input: ['eat', 'tea', 'tan', 'ate', 'nat', 'bat'] -> Output: groups of anagrams",
        "constraints": "1 <= number of words <= 10^4.",
        "expected_approach": "Use a canonical key such as sorted letters or a character-frequency tuple for a hash map.",
        "hint": "Anagrams share the same normalized representation.",
        "explanation": "Mapping each word to a canonical key groups matching signatures in expected O(n * m log m) time when sorting words.",
    },
    {
        "topic": "Stacks & Queues",
        "difficulty": "Easy",
        "title": "Valid Parentheses",
        "problem_statement": "Given a string containing brackets, determine whether every opening bracket is closed in the correct order.",
        "example": "Input: s = '([]{})' -> Output: true",
        "constraints": "0 <= len(s) <= 10^4.",
        "expected_approach": "Use a stack to match each closing bracket with the most recent unmatched opening bracket.",
        "hint": "The last opening bracket must be the first one closed.",
        "explanation": "A stack checks properly nested brackets in O(n) time and O(n) space.",
    },
    {
        "topic": "Stacks & Queues",
        "difficulty": "Medium",
        "title": "Implement Queue Using Stacks",
        "problem_statement": "Implement a first-in-first-out queue using two last-in-first-out stacks.",
        "example": "Operations: push(1), push(2), peek() -> 1, pop() -> 1",
        "constraints": "Queue operations should be amortized O(1).",
        "expected_approach": "Use one stack for incoming values and another for outgoing values, transferring only when needed.",
        "hint": "Reverse the incoming order when the outgoing stack is empty.",
        "explanation": "Each value moves between stacks at most once, giving amortized O(1) operations.",
    },
    {
        "topic": "Searching & Sorting",
        "difficulty": "Easy",
        "title": "Binary Search",
        "problem_statement": "Given a sorted array and a target, return its index or -1 if it is not present.",
        "example": "Input: nums = [-1, 0, 3, 5, 9, 12], target = 9 -> Output: 4",
        "constraints": "1 <= len(nums) <= 10^5; nums is sorted in ascending order.",
        "expected_approach": "Repeatedly compare the target with the middle element and discard half of the search interval.",
        "hint": "Maintain inclusive or exclusive low and high bounds consistently.",
        "explanation": "Binary search runs in O(log n) time on a sorted array.",
    },
    {
        "topic": "Searching & Sorting",
        "difficulty": "Medium",
        "title": "Merge Intervals",
        "problem_statement": "Given a list of intervals, merge all overlapping intervals and return the resulting list.",
        "example": "Input: [[1,3],[2,6],[8,10],[15,18]] -> Output: [[1,6],[8,10],[15,18]]",
        "constraints": "1 <= number of intervals <= 10^4.",
        "expected_approach": "Sort intervals by start, then merge each interval with the last output interval when they overlap.",
        "hint": "After sorting, only the most recently merged interval can overlap the current one.",
        "explanation": "Sorting dominates the runtime, giving O(n log n) time and O(n) output space.",
    },
    {
        "topic": "Graphs",
        "difficulty": "Medium",
        "title": "Number of Islands",
        "problem_statement": "Given a grid of land and water cells, count the connected groups of land using four-directional adjacency.",
        "example": "Input: [['1','1','0'],['0','1','0'],['1','0','1']] -> Output: 3",
        "constraints": "The grid contains at most 10^5 cells.",
        "expected_approach": "Scan the grid and run DFS or BFS from each unvisited land cell, marking its component visited.",
        "hint": "Each new unvisited land cell starts one island traversal.",
        "explanation": "Each cell is visited at most once, so the traversal is O(rows * columns).",
    },
    {
        "topic": "Graphs",
        "difficulty": "Medium",
        "title": "Course Schedule",
        "problem_statement": "Given courses and prerequisite pairs, determine whether it is possible to complete every course.",
        "example": "Input: courses = 2, prerequisites = [[1,0]] -> Output: true",
        "constraints": "1 <= number of courses <= 10^5.",
        "expected_approach": "Detect cycles in the directed prerequisite graph using topological sorting or DFS states.",
        "hint": "A directed cycle means some course depends on itself through prerequisites.",
        "explanation": "Topological sorting determines whether all vertices can be processed in O(V + E) time.",
    },
    {
        "topic": "Dynamic Programming",
        "difficulty": "Easy",
        "title": "Climbing Stairs",
        "problem_statement": "Count the distinct ways to reach step n when each move climbs either one or two steps.",
        "example": "Input: n = 4 -> Output: 5",
        "constraints": "1 <= n <= 45.",
        "expected_approach": "Use the recurrence ways[n] = ways[n - 1] + ways[n - 2], storing only the previous two values if desired.",
        "hint": "The final move comes from either one step below or two steps below.",
        "explanation": "The recurrence can be evaluated in O(n) time and O(1) extra space.",
    },
    {
        "topic": "Dynamic Programming",
        "difficulty": "Medium",
        "title": "Coin Change",
        "problem_statement": "Given coin denominations and an amount, return the fewest coins needed to make that amount, or -1 if impossible.",
        "example": "Input: coins = [1, 2, 5], amount = 11 -> Output: 3",
        "constraints": "1 <= number of coin types <= 12; 0 <= amount <= 10^4.",
        "expected_approach": "Use a one-dimensional DP table where each amount stores the minimum coins needed so far.",
        "hint": "For each amount, try every coin that does not exceed it.",
        "explanation": "Bottom-up dynamic programming runs in O(amount * number_of_coins) time.",
    },
]


def get_dsa_topics():
    return list(dict.fromkeys(question["topic"] for question in DSA_BANK))


def get_dsa_questions(topic: str):
    return [question for question in DSA_BANK if question["topic"].lower() == topic.lower()]


def get_dsa_question(topic: str = None, title: str = None):
    if topic:
        filtered = get_dsa_questions(topic)
        if filtered:
            if title:
                for question in filtered:
                    if question["title"].lower() == title.lower():
                        return question
            return random.choice(filtered)
    return random.choice(DSA_BANK)


def evaluate_dsa_answer(question: dict, user_code: str):
    snippet = (user_code or "").strip().lower()
    q = question or {}
    positive_markers = [
        "def ", "return ", "if ", "for ", "while ", "dict", "hash", "map", "set", "len(", "append",
        "index", "traverse", "queue", "stack", "left", "right"
    ]
    score = 35
    if any(marker in snippet for marker in positive_markers):
        score += 30
    if "return" in snippet:
        score += 15
    if any(word in snippet for word in ["hash", "dict", "set", "map", "pointer", "queue", "stack"]):
        score += 20
    if "pass" in snippet or "todo" in snippet:
        score = min(score, 40)
    if "print(" in snippet:
        score += 5

    score = max(0, min(100, score))

    if score >= 80:
        verdict = "Strong solution structure."
    elif score >= 60:
        verdict = "Good start. Add more direct algorithmic logic and edge-case handling."
    else:
        verdict = "The approach needs more structure. Review the expected approach and try again."

    return {
        "score": score,
        "verdict": verdict,
        "expected_approach": q.get("expected_approach", ""),
        "hint": q.get("hint", ""),
        "explanation": q.get("explanation", ""),
    }
