import heapq
from collections import deque, defaultdict
import requests

def load_dictionary(word_length):
    """Fetch and filter words of the required length from an API."""
    url = "https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt"
    response = requests.get(url)
    if response.status_code == 200:
        words = set(word.strip() for word in response.text.split() if len(word.strip()) == word_length)
        return words
    else:
        print("Error fetching words from API.")
        return set()

def build_graph(words):
    """Construct a graph where words differing by one letter are connected."""
    adjacency_list = defaultdict(list)
    word_buckets = defaultdict(list)
    
    for word in words:
        for i in range(len(word)):
            bucket = word[:i] + '_' + word[i+1:]
            word_buckets[bucket].append(word)
    
    for bucket, word_list in word_buckets.items():
        for word1 in word_list:
            for word2 in word_list:
                if word1 != word2:
                    adjacency_list[word1].append(word2)
    
    return adjacency_list

def bfs(start, goal, graph):
    """Breadth-First Search to find the shortest path."""
    queue = deque([(start, [start])])
    visited = set()
    while queue:
        word, path = queue.popleft()
        if word == goal:
            return path
        for neighbor in graph.get(word, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    return None

def ucs(start, goal, graph):
    """Uniform Cost Search for the shortest path."""
    pq = [(0, start, [start])]
    visited = set()
    while pq:
        cost, word, path = heapq.heappop(pq)
        if word == goal:
            return path
        if word in visited:
            continue
        visited.add(word)
        for neighbor in graph.get(word, []):
            heapq.heappush(pq, (cost + 1, neighbor, path + [neighbor]))
    return None

def heuristic(word, goal):
    """Heuristic function for A* (h(n) = number of different letters)."""
    return sum(1 for a, b in zip(word, goal) if a != b)

def a_star(start, goal, graph):
    """A* Search Algorithm to find the shortest transformation path."""
    pq = [(heuristic(start, goal), 0, start, [start])]
    visited = set()
    while pq:
        _, cost, word, path = heapq.heappop(pq)
        if word == goal:
            return path
        if word in visited:
            continue
        visited.add(word)
        for neighbor in graph.get(word, []):
            new_cost = cost + 1
            heapq.heappush(pq, (new_cost + heuristic(neighbor, goal), new_cost, neighbor, path + [neighbor]))
    return None

def play_game():
    print("Welcome to Word Ladder Adventure!")
    start = input("Enter start word: ").lower()
    goal = input("Enter goal word: ").lower()
    
    if len(start) != len(goal):
        print("Words must be of the same length.")
        return
    
    dictionary = load_dictionary(len(start))
    if start not in dictionary or goal not in dictionary:
        print("Invalid words. Ensure both words exist in the dictionary.")
        return
    
    graph = build_graph(dictionary)
    
    print("Choose search algorithm:")
    print("1. Breadth-First Search (BFS)")
    print("2. Uniform Cost Search (UCS)")
    print("3. A* Search")
    choice = input("Enter choice (1/2/3): ")
    
    if choice == "1":
        path = bfs(start, goal, graph)
    elif choice == "2":
        path = ucs(start, goal, graph)
    elif choice == "3":
        path = a_star(start, goal, graph)
    else:
        print("Invalid choice.")
        return
    
    if path:
        print("Solution path:", " -> ".join(path))
        print(f"Total steps: {len(path) - 1}")
    else:
        print("No valid transformation path found.")

if __name__ == "__main__":
    play_game()
