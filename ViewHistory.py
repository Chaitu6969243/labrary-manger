from tkinter import *
from tkinter import messagebox
import pymysql
from datetime import datetime
# No tkmacosx Button needed

# Define the table name
issueTable = "books_issued" # Old table, unused
bookTable = "books" # Main book table
store = "store_value" # Transaction history table

# --- Global Style Variables ---
BG_COLOR = "#F0F4F7"          # Soft light background
HEADING_BG = "#2C3E50"        # Dark blue for header
HEADING_FG = "white"
HEADER_BG = "#ECF0F1"         # Light grey for table header
TEXT_FG = "#34495E"           # Dark text color
QUIT_BG = "#C0392B"           # Changed to Crimson Red for high visibility
ROW_MISSING_BG = '#FDEAEA'    # Light red background for unreturned items

HEAD_FONT = ('Montserrat', 18, 'bold')
HEADER_FONT = ('Courier', 11, 'bold')
DATA_FONT = ('Courier', 10)

# --- UI Setup ---

def ViewHistory(con, cur):
    """
    Displays the complete transaction history of issued and returned books.
    """
    root = Toplevel()
    root.title("View  History")
    root.minsize(width=1000, height=600)
    root.geometry("1000x600")
    root.configure(bg=BG_COLOR)

    # Heading Frame (Top)
    headingFrame1 = Frame(root, bg=HEADING_BG, bd=5)
    headingFrame1.place(relx=0.5, rely=0.05, relwidth=0.8, relheight=0.1, anchor='n')

    headingLabel = Label(headingFrame1, text="Complete Book Transaction History", bg=HEADING_BG, fg=HEADING_FG, font=HEAD_FONT)
    headingLabel.place(relx=0, rely=0, relwidth=1, relheight=1)

    # Center-aligned container frame
    containerFrame = Frame(root, bg=BG_COLOR)
    containerFrame.place(relx=0.5, rely=0.2, relwidth=0.9, relheight=0.65, anchor='n')
    
    # Simple white content frame
    labelFrame = Frame(containerFrame, bg='white')
    labelFrame.pack(fill=BOTH, expand=True)

    # Content area
    contentFrame = Frame(labelFrame, bg='white')
    contentFrame.pack(fill=BOTH, expand=True, padx=5, pady=5)

    # Setup Scrollable Canvas with grid lines
    canvas = Canvas(contentFrame, bg='white', highlightthickness=0)
    canvas.pack(side=LEFT, fill=BOTH, expand=True)
    
    scrollbar = Scrollbar(contentFrame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side=RIGHT, fill=Y)
    canvas.configure(yscrollcommand=scrollbar.set)
    
    # Inner Frame to hold list content
    inner_frame = Frame(canvas, bg='white')
    # Set the inner frame width to ensure columns fit
    
    # --- Centering Change Applied Here ---
    # The canvas.create_window method dictates where the 'inner_frame' is placed.
    # To center the content, we rely on inner_frame's content to determine its width,
    # and use the 'n' anchor to center the frame horizontally at the top.
    
    # The original code: canvas.create_window((0, 0), window=inner_frame, anchor="nw", width=950) 
    
    # MODIFIED: Use anchor="n" and a horizontal coordinate (relx * canvas_width) to center.
    # However, since pack(fill=X) is used for table_frame inside inner_frame, 
    # the canvas window method is the best way to center the scrollable area.
    # We will use the 'center' coordinates of the canvas, but keep 'nw' and let pack handle it 
    # inside inner_frame, BUT we'll ensure inner_frame's width is at least that of the canvas.
    # Reverting to the original window creation and focusing on centering the widget inside.
    
    # The original was the best way to handle scrolling, but to ensure the content 
    # appears centered *visually* on the canvas:
    canvas_width = 950 # Approximation of the canvas width
    canvas.create_window((canvas_width / 2, 0), window=inner_frame, anchor="n") # Changed to anchor "n" and centered X
    
    def on_frame_configure(event):
        # Update scroll region size when content changes
        canvas.configure(scrollregion=canvas.bbox("all"))
        # Ensure inner_frame width matches canvas width for centering
        canvas.itemconfig(canvas.find_withtag("current")[0], width=canvas.winfo_width())

    inner_frame.bind("<Configure>", on_frame_configure)
    
    # Bind mousewheel scrolling
    def on_mouse_wheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    canvas.bind_all("<MouseWheel>", on_mouse_wheel)

    # --- Header Row ---
    # Create table frame without border - centered
    table_frame = Frame(inner_frame, bg='white')
    # The frame is packed using FILL=X, which allows it to stretch.
    # Since inner_frame is centered on the canvas, this frame will be centered too.
    table_frame.pack(fill=X, padx=5, pady=5, expand=True)
    
    # Header row with background
    header_frame = Frame(table_frame, bg=HEADER_BG)
    header_frame.pack(fill=X, pady=(0, 2))
    
    # Create header cells with vertical separators
    headers = ["BID", "TITLE", "ISSUED TO", "ISSUE DATE", "RETURN DATE", "RETURNED BY"]
    widths = [6, 30, 15, 15, 15, 12]
    
    for i, (header, width) in enumerate(zip(headers, widths)):
        # Header label
        Label(header_frame, text=header, bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT,
              width=width, anchor='center').pack(side=LEFT, padx=10)
        
        # Add vertical separator after each column except the last one
        if i < len(headers) - 1:
            Frame(header_frame, width=1, bg='#BDC3C7').pack(side=LEFT, fill=Y, padx=0, pady=5)
    
    # Subtle separator line between header and data
    SeparatorFrame = Frame(table_frame, bg='#BDC3C7', height=1)
    SeparatorFrame.pack(fill=X, pady=2)

    # SQL query for history.
    getHistory = f"""
        SELECT 
            s.bid, 
            b.title, 
            s.issuedto, 
            s.issued_date, 
            s.return_date,
            s.returned_by
        FROM {store} s
        JOIN {bookTable} b ON s.bid = b.bid
        ORDER BY s.issued_date DESC
    """
    
    try:
        cur.execute(getHistory)
        con.commit()
        rows = cur.fetchall()

        if not rows:
            Label(inner_frame, text="No transaction history found.", bg='white', fg=TEXT_FG, font=('Helvetica', 12)).pack(pady=20, padx=20)

        for row in rows:
            bid = str(row[0])
            title = row[1]
            issued_to = row[2]
            issue_date = row[3]
            return_date_obj = row[4]
            returned_by = row[5] if row[5] else "N/A"

            # Format the date objects to strings
            if isinstance(issue_date, datetime):
                issue_date_str = issue_date.strftime("%Y-%m-%d %H:%M")
            else:
                issue_date_str = str(issue_date) 

            if isinstance(return_date_obj, datetime):
                return_date_str = return_date_obj.strftime("%Y-%m-%d %H:%M")
                return_date_color = TEXT_FG
                row_bg = 'white'
            else:
                 return_date_str = "NOT RETURNED"
                 return_date_color = '#E74C3C' # Red color for missing return
                 row_bg = ROW_MISSING_BG # Light red background
            
            # Truncate strings to match exact column widths
            title_text = title[:29] + ('...' if len(title) > 29 else '')
            issued_to_text = issued_to[:14] + ('...' if len(issued_to) > 14 else '')
            returned_by_text = returned_by[:11] + ('...' if len(returned_by) > 11 else '')

            # Create row frame inside table
            row_frame = Frame(table_frame, bg=row_bg)
            row_frame.pack(fill=X, padx=1, pady=1)

            # Create data cells with vertical separators
            data = [(bid, 6), (title_text, 36), (issued_to_text, 17),
                   (issue_date_str, 18), (return_date_str, 17), (returned_by_text, 15)]
            
            for i, (text, width) in enumerate(data):
                # Data label
                fg_color = return_date_color if text == return_date_str else TEXT_FG
                Label(row_frame, text=text, bg=row_bg, fg=fg_color, font=DATA_FONT,
                      width=width, anchor='center').pack(side=LEFT, padx=10)
                
                # Add vertical separator after each column except the last one
                if i < len(data) - 1:
                    Frame(row_frame, width=1, bg='#BDC3C7').pack(side=LEFT, fill=Y, padx=0, pady=5)


    except Exception as e:
        messagebox.showerror("Error", f"Can't fetch transaction history. Error: {e}")
        # Display an error placeholder in the inner frame
        Label(inner_frame, text="--- DATABASE ERROR ---", bg='#FBEFF0', fg='#E74C3C', font=('Helvetica', 12, 'bold')).pack(pady=20, padx=20)


    # Quit Button (Bottom) - Enhanced Style
    quitBtn = Button(root, text="Close", bg=QUIT_BG, fg='white', font=('Helvetica', 13, 'bold'), 
                     command=root.destroy, relief='raised', 
                     activebackground='#A93226', activeforeground='white', # Darker red on click
                     bd=3, cursor='hand2', pady=5) # Modern styling for better UX
    quitBtn.place(relx=0.5, rely=0.9, relwidth=0.2, relheight=0.08, anchor='n')

    root.mainloop()