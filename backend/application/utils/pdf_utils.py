def render_activity_html(username, total_bookings, total_spent, most_used_lot):
    return f"""
    <html>
    <head>
        <style>
            body {{
                font-family: Arial, sans-serif;
                color: #333;
                padding: 20px;
            }}
            h2 {{
                color: #444;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }}
            td, th {{
                border: 1px solid #ccc;
                padding: 10px;
                text-align: left;
            }}
            th {{
                background-color: #f2f2f2;
            }}
        </style>
    </head>
    <body>
        <h2>📊 Monthly Parking Summary for {username}</h2>
        <table>
            <tr>
                <th>Total Bookings</th>
                <td>{total_bookings}</td>
            </tr>
            <tr>
                <th>Total Spent</th>
                <td>Rs. {total_spent:.2f}</td>
            </tr>
            <tr>
                <th>Most Used Lot</th>
                <td>{most_used_lot}</td>
            </tr>
        </table>
        <p>Thank you for using our parking platform!</p>
    </body>
    </html>
    """
