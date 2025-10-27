#!/usr/bin/env python3
"""
Negotiation Dashboard Generator (Chart.js version)

Usage:
    python neg_dashboard.py dialogues.csv 50
    -> will generate dashboard for Dialogue 50
"""

import sys
import re
import pandas as pd
import json

# --- Heuristics ---
ITEM_WORDS_RE = r"\b(book|books|hat|hats|ball|balls)\b"
OFFER_PHRASES = [
    r"\bi would like\b", r"\bi want\b", r"\bcan i have\b", r"\boffer\b",
    r"\bgive\b", r"\btake\b", r"\bi will take\b", r"\bi'll take\b"
]
ACCEPTANCE_RE = r"\bdeal\b|\bok\b|\baccept\b"
SPEAKER_RE = r"^\s*(you|them)\s*:\s*(.*)$"

# --- Helpers ---
def read_csv(file_path):
    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    if "Dialogue Text" not in df.columns:
        raise ValueError("CSV must contain a 'Dialogue Text' column.")
    return df

def split_turns(dialogue_text):
    parts = re.split(r"\s*\|\s*", dialogue_text.strip())
    turns = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        m = re.match(SPEAKER_RE, p, flags=re.IGNORECASE)
        if m:
            speaker = m.group(1).lower()
            utt = m.group(2).strip()
        else:
            speaker, utt = "unknown", p
        turns.append((speaker, utt))
    return turns

def is_offer(utt):
    text = utt.lower()
    if re.search(ACCEPTANCE_RE, text):
        return False
    if re.search(ITEM_WORDS_RE, text):
        return True
    for ph in OFFER_PHRASES:
        if re.search(ph, text):
            return True
    return False

def is_question(utt):
    return "?" in utt

def analyze_dialogue(dialogue_text):
    turns = split_turns(dialogue_text)
    stats = {
        "offers_you": 0, "offers_them": 0, "offers_unknown": 0,
        "total_offers": 0, "questions": 0,
        "total_turns": len(turns),
        "acceptance_turn": None,
        "turns": turns
    }
    for idx, (speaker, utt) in enumerate(turns, start=1):
        if is_question(utt):
            stats["questions"] += 1
        if re.search(ACCEPTANCE_RE, utt.lower()) and stats["acceptance_turn"] is None:
            stats["acceptance_turn"] = idx
        if is_offer(utt):
            stats["total_offers"] += 1
            if speaker == "you":
                stats["offers_you"] += 1
            elif speaker == "them":
                stats["offers_them"] += 1
            else:
                stats["offers_unknown"] += 1
    if stats["acceptance_turn"]:
        stats["negotiation_length"] = stats["acceptance_turn"]
        stats["ended_with_deal"] = True
    else:
        stats["negotiation_length"] = stats["total_turns"]
        stats["ended_with_deal"] = False
    return stats

# --- Dashboard ---
def generate_dashboard(dialogue_num, dialogue_text, stats):
    # Prepare timeline data
    timeline_points = []
    colors = []
    for i, (sp, utt) in enumerate(stats["turns"], start=1):
        if sp == "you":
            y = 0
        elif sp == "them":
            y = 1
        else:
            y = 2
        timeline_points.append(f"{{x:{i}, y:{y}}}")
        if is_offer(utt):
            colors.append("'red'")
        elif is_question(utt):
            colors.append("'blue'")
        elif re.search(ACCEPTANCE_RE, utt.lower()):
            colors.append("'green'")
        else:
            colors.append("'gray'")

    html = f"""
    <html>
    <head>
      <title>Dashboard Dialogue {dialogue_num}</title>
      <style>
        body {{ font-family: Arial, sans-serif; padding:20px; background:#fafafa; }}
        .panel {{ background:white; padding:15px; margin:15px 0; border-radius:8px; }}
        canvas {{ max-width: 100%; height: 300px !important; }}
        .chart-container {{ height: 300px; width: 100%; }}
        pre {{ 
          white-space: pre-wrap; 
          font-size: 16px; 
          line-height: 1.6; 
          color: #2c3e50; 
          background: #f8f9fa; 
          padding: 20px; 
          border-radius: 8px; 
          border-left: 4px solid #3498db; 
          margin: 10px 0; 
        }}
        
        /* Metrics Grid Styles */
        .metrics-grid {{ 
          display: grid; 
          grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); 
          gap: 15px; 
          margin-top: 15px; 
        }}
        .metric-item {{ 
          text-align: center; 
          padding: 20px 15px; 
          background: #f8f9fa; 
          border-radius: 12px; 
          position: relative;
          transition: transform 0.2s ease;
        }}
        .metric-item:hover {{
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        .metric-value {{ 
          font-size: 28px; 
          font-weight: bold; 
          color: #2c3e50; 
          margin-bottom: 8px; 
        }}
        .metric-color-indicator {{
          width: 40px;
          height: 6px;
          border-radius: 3px;
          margin: 0 auto;
        }}
        
        /* Color coding for different metrics */
        .offers-you .metric-color-indicator {{ background: #e74c3c; }}
        .offers-them .metric-color-indicator {{ background: #f39c12; }}
        .total-offers .metric-color-indicator {{ background: #9b59b6; }}
        .questions .metric-color-indicator {{ background: #3498db; }}
        .negotiation-length .metric-color-indicator {{ background: #27ae60; }}
        .deal-status .metric-color-indicator {{ background: #2ecc71; }}
        
        /* Color Legend Styles */
        .color-legend {{
          margin-top: 20px;
          padding: 15px;
          background: #f8f9fa;
          border-radius: 8px;
          border: 1px solid #e9ecef;
        }}
        .color-legend h3 {{
          margin: 0 0 15px 0;
          font-size: 14px;
          color: #495057;
          text-transform: uppercase;
          letter-spacing: 0.5px;
        }}
        .legend-items {{
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
          gap: 10px;
        }}
        .legend-item {{
          display: flex;
          align-items: center;
          gap: 8px;
        }}
        .legend-color {{
          width: 20px;
          height: 4px;
          border-radius: 2px;
        }}
        .legend-item span {{
          font-size: 12px;
          color: #6c757d;
        }}
        
        /* Chat Interface Styles */
        .chat-panel {{ 
          background: #1a1a1a; 
          color: white; 
          padding: 0; 
          margin: 15px 0; 
          border-radius: 8px; 
          overflow: hidden;
        }}
        
        .chat-header {{ 
          display: flex; 
          align-items: center; 
          padding: 15px 20px; 
          background: #2c2c2c; 
          border-bottom: 1px solid #333; 
        }}
        
        .chat-avatar {{ 
          width: 40px; 
          height: 40px; 
          background: #3498db; 
          border-radius: 50%; 
          margin-right: 12px; 
        }}
        
        .chat-header h2 {{ 
          margin: 0; 
          color: white; 
          font-size: 18px; 
        }}
        
        .chat-container {{ 
          height: 400px; 
          overflow-y: auto; 
          padding: 20px; 
          background: #1a1a1a; 
        }}
        
        .chat-message {{ 
          margin-bottom: 20px; 
          display: flex; 
          align-items: flex-start; 
        }}
        
        .chat-message.left {{ 
          justify-content: flex-start; 
        }}
        
        .chat-message.right {{ 
          justify-content: flex-end; 
        }}
        
        .message-bubble {{ 
          max-width: 70%; 
          padding: 12px 16px; 
          border-radius: 18px; 
          position: relative; 
          word-wrap: break-word; 
        }}
        
        .message-bubble.left {{ 
          background: #404040; 
          color: white; 
        }}
        
        .message-bubble.right {{ 
          background: #3498db; 
          color: white; 
        }}
        
        .message-bubble.offer {{ 
          border-left: 4px solid #e74c3c; 
        }}
        
        .message-bubble.question {{ 
          border-left: 4px solid #f39c12; 
        }}
        
        .message-bubble.promise {{ 
          border-left: 4px solid #9b59b6; 
        }}
        
        .message-bubble.answer {{ 
          border-left: 4px solid #27ae60; 
        }}
        
        .message-bubble.acceptance {{ 
          border-left: 4px solid #2ecc71; 
        }}
        
        .message-meta {{ 
          font-size: 11px; 
          color: #bdc3c7; 
          margin-top: 4px; 
        }}
        
        .message-meta.left {{ 
          text-align: left; 
        }}
        
        .message-meta.right {{ 
          text-align: right; 
        }}
        
        /* Timeline Slider Styles */
        .timeline-slider-container {{ 
          padding: 20px; 
          background: #2c2c2c; 
          border-top: 1px solid #333; 
        }}
        
        .timeline-slider {{ 
          position: relative; 
          width: 100%; 
          height: 60px; 
        }}
        
        .timeline-track {{ 
          position: relative; 
          width: 100%; 
          height: 4px; 
          background: #404040; 
          border-radius: 2px; 
          margin: 20px 0; 
        }}
        
        .timeline-markers {{ 
          position: absolute; 
          top: 0; 
          left: 0; 
          width: 100%; 
          height: 100%; 
        }}
        
        .timeline-marker {{ 
          position: absolute; 
          top: -3px; 
          width: 8px; 
          height: 8px; 
          border-radius: 50%; 
          cursor: pointer; 
          transition: all 0.2s ease; 
        }}
        
        .timeline-marker:hover {{ 
          transform: scale(1.3); 
        }}
        
        .timeline-marker.offer {{ background: #e74c3c; }}
        .timeline-marker.question {{ background: #f39c12; }}
        .timeline-marker.promise {{ background: #9b59b6; }}
        .timeline-marker.answer {{ background: #27ae60; }}
        .timeline-marker.acceptance {{ background: #2ecc71; }}
        .timeline-marker.regular {{ background: #95a5a6; }}
        
        .timeline-handle {{ 
          position: absolute; 
          top: -8px; 
          width: 20px; 
          height: 20px; 
          background: #3498db; 
          border-radius: 50%; 
          cursor: grab; 
          transition: all 0.2s ease; 
          box-shadow: 0 2px 6px rgba(0,0,0,0.3); 
        }}
        
        .timeline-handle:hover {{ 
          transform: scale(1.1); 
          box-shadow: 0 4px 12px rgba(52, 152, 219, 0.4); 
        }}
        
        .timeline-handle:active {{ 
          cursor: grabbing; 
        }}
        
        .timeline-labels {{ 
          display: flex; 
          justify-content: space-between; 
          color: #bdc3c7; 
          font-size: 12px; 
          margin-top: 10px; 
        }}
        
        .timeline-tooltip {{ 
          position: absolute; 
          bottom: 100%; 
          left: 50%; 
          transform: translateX(-50%); 
          background: #34495e; 
          color: white; 
          padding: 8px 12px; 
          border-radius: 6px; 
          font-size: 12px; 
          opacity: 0; 
          pointer-events: none; 
          transition: opacity 0.2s ease; 
          white-space: nowrap; 
          z-index: 1000; 
        }}
        
        .timeline-tooltip::after {{ 
          content: ''; 
          position: absolute; 
          top: 100%; 
          left: 50%; 
          transform: translateX(-50%); 
          border: 5px solid transparent; 
          border-top-color: #34495e; 
        }}
        
        .timeline-tooltip.show {{ 
          opacity: 1; 
        }}
        
        .tooltip-content {{ 
          text-align: center; 
        }}
        
        .tooltip-turn {{ 
          font-weight: bold; 
          margin-bottom: 4px; 
        }}
        
        .tooltip-speaker {{ 
          color: #3498db; 
          font-size: 11px; 
          margin-bottom: 2px; 
        }}
        
        .tooltip-text {{ 
          max-width: 200px; 
          white-space: normal; 
          margin-bottom: 4px; 
        }}
        
        .tooltip-type {{ 
          font-size: 10px; 
          color: #bdc3c7; 
        }}
      </style>
      <script src="https://cdn.jsdelivr.net/npm/chart.js
      "></script>
    </head>
    <body>
      <h1>Negotiation Dashboard — Dialogue {dialogue_num}</h1>

      <div class="panel">
        <h2 style="color: #2c3e50; margin-bottom: 15px; font-size: 20px;">Original Dialogue</h2>
        <pre>{dialogue_text}</pre>
      </div>

      <div class="panel">
        <h2>Metrics</h2>
        <p><b>Offers by you:</b> {stats['offers_you']}</p>
        <p><b>Offers by them:</b> {stats['offers_them']}</p>
        <p><b>Total offers:</b> {stats['total_offers']}</p>
        <p><b>Questions:</b> {stats['questions']}</p>
        <p><b>Negotiation length:</b> {stats['negotiation_length']} turns</p>
        <p><b>Ended with deal:</b> {stats['ended_with_deal']}</p>
      </div>

      <div class="panel">
        <h2>Offers by Party</h2>
        <div class="chart-container">
        <canvas id="offersChart"></canvas>
        </div>
      </div>

      <div class="panel">
        <h2>Summary Counts</h2>
        <div class="chart-container">
        <canvas id="countsChart"></canvas>
        </div>
      </div>

      <div class="panel">
        <h2>Key Metrics</h2>
        <div class="metrics-grid">
          <div class="metric-item offers-you">
            <div class="metric-value">{stats['offers_you']}</div>
            <div class="metric-color-indicator"></div>
          </div>
          <div class="metric-item offers-them">
            <div class="metric-value">{stats['offers_them']}</div>
            <div class="metric-color-indicator"></div>
          </div>
          <div class="metric-item total-offers">
            <div class="metric-value">{stats['total_offers']}</div>
            <div class="metric-color-indicator"></div>
          </div>
          <div class="metric-item questions">
            <div class="metric-value">{stats['questions']}</div>
            <div class="metric-color-indicator"></div>
          </div>
          <div class="metric-item negotiation-length">
            <div class="metric-value">{stats['negotiation_length']}</div>
            <div class="metric-color-indicator"></div>
          </div>
          <div class="metric-item deal-status">
            <div class="metric-value">{'Yes' if stats['ended_with_deal'] else 'No'}</div>
            <div class="metric-color-indicator"></div>
          </div>
        </div>
        
        <div class="color-legend">
          <h3>Color Legend:</h3>
          <div class="legend-items">
            <div class="legend-item">
              <div class="legend-color offers-you"></div>
              <span>Your Offers</span>
            </div>
            <div class="legend-item">
              <div class="legend-color offers-them"></div>
              <span>Their Offers</span>
            </div>
            <div class="legend-item">
              <div class="legend-color total-offers"></div>
              <span>Total Offers</span>
            </div>
            <div class="legend-item">
              <div class="legend-color questions"></div>
              <span>Questions</span>
            </div>
            <div class="legend-item">
              <div class="legend-color negotiation-length"></div>
              <span>Conversation Length</span>
            </div>
            <div class="legend-item">
              <div class="legend-color deal-status"></div>
              <span>Deal Status</span>
            </div>
          </div>
        </div>
      </div>

      <div class="panel chat-panel">
        <div class="chat-header">
          <div class="chat-avatar"></div>
          <h2>Negotiation Dialogue — Chat</h2>
        </div>
        
        <div class="chat-container" id="chatContainer">
          <!-- Chat messages will be dynamically inserted here -->
        </div>
        
        <div class="timeline-slider-container">
          <div class="timeline-slider">
            <div class="timeline-track">
              <div class="timeline-markers" id="timelineMarkers"></div>
              <div class="timeline-handle" id="timelineHandle"></div>
            </div>
            <div class="timeline-labels">
              <span class="timeline-start">Turn 1</span>
              <span class="timeline-end">Turn {stats['total_turns']}</span>
            </div>
            <div class="timeline-tooltip" id="timelineTooltip">
              <div class="tooltip-content">
                <div class="tooltip-turn">Turn <span id="tooltipTurnNum">1</span></div>
                <div class="tooltip-speaker" id="tooltipSpeaker">You</div>
                <div class="tooltip-text" id="tooltipText">Dialogue content...</div>
                <div class="tooltip-type" id="tooltipType">Regular</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <script>
      // Offers by Party
      new Chart(document.getElementById('offersChart'), {{
          type: 'bar',
          data: {{
              labels: ['You', 'Them', 'Unknown'],
              datasets: [{{
                  label: 'Offers',
                  data: [{stats['offers_you']}, {stats['offers_them']}, {stats['offers_unknown']}],
                  backgroundColor: ['#4caf50','#2196f3','#ff9800']
              }}]
          }},
          options: {{
              responsive: true,
              maintainAspectRatio: false,
              plugins: {{ legend: {{ display: false }} }}
          }}
      }});

      // Summary Counts
      new Chart(document.getElementById('countsChart'), {{
          type: 'bar',
          data: {{
              labels: ['Total Offers', 'Questions', 'Turns'],
              datasets: [{{
                  label: 'Counts',
                  data: [{stats['total_offers']}, {stats['questions']}, {stats['total_turns']}],
                  backgroundColor: ['#4caf50','#2196f3','#9c27b0']
              }}]
          }},
          options: {{
              responsive: true,
              maintainAspectRatio: false,
              plugins: {{ legend: {{ display: false }} }}
          }}
      }});

      // Chat Interface and Timeline Slider
      const timelineData = {json.dumps(stats['turns'])};
      const chatContainer = document.getElementById('chatContainer');
      const timelineHandle = document.getElementById('timelineHandle');
      const timelineMarkers = document.getElementById('timelineMarkers');
      const timelineTooltip = document.getElementById('timelineTooltip');
      const tooltipTurnNum = document.getElementById('tooltipTurnNum');
      const tooltipSpeaker = document.getElementById('tooltipSpeaker');
      const tooltipText = document.getElementById('tooltipText');
      const tooltipType = document.getElementById('tooltipType');
      
      let currentTurn = 1;
      let isDragging = false;
      
      // Helper functions for message classification
      function getMessageType(utterance) {{
        const text = utterance.toLowerCase();
        
        // Check for offers
        const itemWords = /\b(book|books|hat|hats|ball|balls)\b/;
        const offerPhrases = [
          /\bi would like\b/, /\bi want\b/, /\bcan i have\b/, /\boffer\b/,
          /\bgive\b/, /\btake\b/, /\bi will take\b/, /\bi'll take\b/
        ];
        
        if (text.includes('deal') || text.includes('ok') || text.includes('accept')) {{
          return 'acceptance';
        }}
        
        if (text.includes('?')) {{
          return 'question';
        }}
        
        if (text.includes('will') || text.includes('promise') || text.includes('guarantee')) {{
          return 'promise';
        }}
        
        if (itemWords.test(text) || offerPhrases.some(phrase => phrase.test(text))) {{
          return 'offer';
        }}
        
        // Check if it's an answer to a question (follows a question)
        return 'answer';
      }}
      
      // Create chat messages
      function createChatMessages() {{
        chatContainer.innerHTML = '';
        
        // Debug: Log the timeline data
        console.log('Timeline data:', timelineData);
        
        if (!timelineData || timelineData.length === 0) {{
          chatContainer.innerHTML = '<div style="color: #bdc3c7; text-align: center; padding: 20px;">No dialogue data available</div>';
          return;
        }}
        
        timelineData.forEach((turn, index) => {{
          const [speaker, utterance] = turn;
          const messageType = getMessageType(utterance);
          const isLeft = speaker === 'them';
          
          const messageDiv = document.createElement('div');
          messageDiv.className = `chat-message ${{isLeft ? 'left' : 'right'}}`;
          
          const bubbleDiv = document.createElement('div');
          bubbleDiv.className = `message-bubble ${{isLeft ? 'left' : 'right'}} ${{messageType}}`;
          bubbleDiv.textContent = utterance;
          
          const metaDiv = document.createElement('div');
          metaDiv.className = `message-meta ${{isLeft ? 'left' : 'right'}}`;
          metaDiv.textContent = `Turn ${{index + 1}} • ${{speaker.charAt(0).toUpperCase() + speaker.slice(1)}}`;
          
          messageDiv.appendChild(bubbleDiv);
          messageDiv.appendChild(metaDiv);
          chatContainer.appendChild(messageDiv);
        }});
        
        // Scroll to bottom
        chatContainer.scrollTop = chatContainer.scrollHeight;
      }}
      
      // Create timeline markers
      function createTimelineMarkers() {{
        timelineMarkers.innerHTML = '';
        timelineData.forEach((turn, index) => {{
          const marker = document.createElement('div');
          marker.className = 'timeline-marker';
          
          const [speaker, utterance] = turn;
          const messageType = getMessageType(utterance);
          
          marker.classList.add(messageType);
          marker.style.left = `${{(index / (timelineData.length - 1)) * 100}}%`;
          
          marker.addEventListener('click', () => {{
            currentTurn = index + 1;
            updateTimeline();
            showTooltip(turn, index + 1);
            scrollToMessage(index);
          }});
          
          marker.addEventListener('mouseenter', () => {{
            showTooltip(turn, index + 1);
          }});
          
          marker.addEventListener('mouseleave', () => {{
            hideTooltip();
          }});
          
          timelineMarkers.appendChild(marker);
        }});
      }}
      
      // Scroll to specific message
      function scrollToMessage(messageIndex) {{
        const messages = chatContainer.querySelectorAll('.chat-message');
        if (messages[messageIndex]) {{
          messages[messageIndex].scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        }}
      }}
      
      function updateTimeline() {{
        const percentage = ((currentTurn - 1) / (timelineData.length - 1)) * 100;
        timelineHandle.style.left = `${{percentage}}%`;
      }}
      
      function showTooltip(turn, turnNum) {{
        const [speaker, utterance] = turn;
        const messageType = getMessageType(utterance);
        const typeLabels = {{
          'offer': 'Offer',
          'question': 'Question', 
          'promise': 'Promise',
          'answer': 'Answer',
          'acceptance': 'Acceptance'
        }};
        
        tooltipTurnNum.textContent = turnNum;
        tooltipSpeaker.textContent = speaker.charAt(0).toUpperCase() + speaker.slice(1);
        tooltipText.textContent = utterance.length > 50 ? utterance.substring(0, 50) + '...' : utterance;
        tooltipType.textContent = typeLabels[messageType] || 'Regular';
        
        timelineTooltip.classList.add('show');
      }}
      
      function hideTooltip() {{
        timelineTooltip.classList.remove('show');
      }}
      
      // Handle dragging
      timelineHandle.addEventListener('mousedown', (e) => {{
        isDragging = true;
        e.preventDefault();
      }});
      
      document.addEventListener('mousemove', (e) => {{
        if (!isDragging) return;
        
        const timelineTrack = document.querySelector('.timeline-track');
        const rect = timelineTrack.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const percentage = Math.max(0, Math.min(100, (x / rect.width) * 100));
        
        timelineHandle.style.left = `${{percentage}}%`;
        
        // Update current turn based on position
        const turnIndex = Math.round((percentage / 100) * (timelineData.length - 1));
        currentTurn = turnIndex + 1;
        
        // Show tooltip for current turn
        if (timelineData[turnIndex]) {{
          showTooltip(timelineData[turnIndex], currentTurn);
          }}
      }});
      
      document.addEventListener('mouseup', () => {{
        isDragging = false;
      }});
      
      // Initialize chat and timeline
      createChatMessages();
      createTimelineMarkers();
      updateTimeline();
      
      // Show initial tooltip
      if (timelineData[0]) {{
        showTooltip(timelineData[0], 1);
      }}
      </script>
    </body>
    </html>
    """

    out = f"dashboard_dialogue_{dialogue_num}.html"
    with open(out,"w",encoding="utf-8") as f:
        f.write(html)
    print(f"Dashboard saved as {out}")

# --- Main ---
if __name__ == "__main__":
    if len(sys.argv)<3:
        print("Usage: python neg_dashboard.py dialogues.csv <dialogue_num>")
        sys.exit(1)

    csv_file, dialogue_num = sys.argv[1], int(sys.argv[2])
    df = read_csv(csv_file)

    if dialogue_num<1 or dialogue_num>len(df):
        print(f"Dialogue number must be between 1 and {len(df)}")
        sys.exit(1)

    row = df.iloc[dialogue_num-1]
    dialogue_text = row["Dialogue Text"]
    stats = analyze_dialogue(dialogue_text)
    generate_dashboard(dialogue_num, dialogue_text, stats)
