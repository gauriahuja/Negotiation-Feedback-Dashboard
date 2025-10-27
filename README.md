# Negotiation Dashboard

An interactive dashboard for visualizing and analyzing negotiation dialogues with a modern chat-style interface and timeline navigation.

## Features

- **Interactive Chat Interface**: View dialogue as modern chat bubbles
- **Timeline Slider**: Navigate through conversation turns with visual timeline
- **Color-Coded Metrics**: Visual indicators for different message types
- **Real-time Analysis**: Automatic classification of offers, questions, promises, and acceptances
- **Responsive Design**: Works on different screen sizes

## Dashboard Components

### Key Metrics Panel
- **Your Offers**: Number of offers made by you
- **Their Offers**: Number of offers made by them  
- **Total Offers**: Combined total of all offers
- **Questions**: Number of questions asked
- **Negotiation Length**: Total number of conversation turns
- **Deal Status**: Whether the negotiation ended successfully

### Chat Interface
- **Message Bubbles**: Left-aligned (them) and right-aligned (you)
- **Color-Coded Borders**: 
  - Red: Offers
  - Orange: Questions
  - Purple: Promises
  - Green: Answers/Acceptances

### Timeline Slider
- **Green Dots**: Represent each conversation turn
- **Blue Handle**: Current position in the conversation
- **Interactive Navigation**: Click dots or drag handle to navigate

## Usage

### Prerequisites
- Python 3.x
- Required packages: pandas, matplotlib

### Running the Dashboard

1. **Navigate to your project directory**
2. **Run the file `neg_dashboard2.py`**
3. **Then run the following command in terminal:**

```bash
& "E:/RESEARCH WORK/visualize dashboards/venv/Scripts/python.exe" `
  "E:/RESEARCH WORK/visualize dashboards/neg_dashboard_project/neg_dashboard2.py" `
  "E:/RESEARCH WORK/visualize dashboards/neg_dashboard_project/dialogues.csv" 50
```

**Note**: Replace `50` with the dialogue number you want to analyze.

### Command Breakdown
- `"E:/RESEARCH WORK/visualize dashboards/venv/Scripts/python.exe"` - Path to your Python executable
- `"E:/RESEARCH WORK/visualize dashboards/neg_dashboard_project/neg_dashboard2.py"` - Path to the dashboard script
- `"E:/RESEARCH WORK/visualize dashboards/neg_dashboard_project/dialogues.csv"` - Path to your dialogue data
- `50` - Dialogue number to analyze (change this number for different dialogues)

### Output
The script will generate an HTML file named `dashboard_dialogue_[number].html` that you can open in any web browser.

## File Structure

```
neg_dashboard_project/
├── neg_dashboard2.py          # Main dashboard generator
├── dialogues.csv              # Dialogue data file
├── dashboard_dialogue_*.html  # Generated dashboard files
└── README.md                  # This file
```

## Dashboard Features

### Message Classification
The system automatically classifies messages as:
- **Offers**: Messages containing items (books, hats, balls) or offer phrases
- **Questions**: Messages containing "?"
- **Promises**: Messages with "will", "promise", or "guarantee"
- **Answers**: Responses to questions
- **Acceptances**: Messages with "deal", "ok", or "accept"

### Interactive Elements
- **Hover Effects**: Hover over timeline markers to see message previews
- **Click Navigation**: Click any timeline marker to jump to that turn
- **Drag Navigation**: Drag the timeline handle to scrub through the conversation
- **Auto-scroll**: Chat automatically scrolls to show relevant messages

## Technical Details

### Dependencies
- **pandas**: Data manipulation and CSV reading
- **Chart.js**: Interactive charts and graphs
- **HTML/CSS/JavaScript**: Frontend interface

### Data Format
The CSV file should contain a "Dialogue Text" column with dialogue data in the format:
```
you: I want the book | them: I'll give you the hat | you: Deal!
```

##  Example Output

When you run the dashboard, you'll see:
1. **Key Metrics**: Summary statistics at the top
2. **Original Dialogue**: Full dialogue text (enhanced readability)
3. **Charts**: Visual representations of offers and counts
4. **Chat Interface**: Interactive conversation view
5. **Timeline Slider**: Navigation tool at the bottom

## Use Cases

- **Research Analysis**: Study negotiation patterns and strategies
- **Educational Tool**: Teach negotiation concepts with visual examples
- **Performance Review**: Analyze negotiation effectiveness
- **Data Visualization**: Present dialogue data in an engaging format

## Notes

- The dashboard automatically detects and highlights different types of negotiation moves
- Color coding provides quick visual identification of conversation patterns
- The timeline slider allows for easy navigation through long conversations
- All dialogue data is processed in real-time for immediate feedback

