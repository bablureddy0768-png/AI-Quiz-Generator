# How to Share Your AI Quiz Generator Online

Follow these steps to show your project to friends using **ngrok**.

## Prerequisites

1.  **Install ngrok**:
    *   Go to [ngrok.com/download](https://ngrok.com/download) and download it.
    *   OR run this in terminal: `winget install ngrok.ngrok`
2.  **Get an Authtoken**:
    *   Sign up for a free account at [dashboard.ngrok.com](https://dashboard.ngrok.com/signup).
    *   Copy your Authtoken from the dashboard.
    *   Run this command in your terminal:
        ```cmd
        ngrok config add-authtoken YOUR_TOKEN_HERE
        ```

## Quick Start (Using the Script)

1.  Double-click the **`share_project.bat`** file in your project folder.
2.  It will open the Backend and Frontend servers for you.
3.  It will ask if you want to start ngrok. Type `Y`.
4.  Since the free version of ngrok usually allows one tunnel at a time (or requires a config file for multiple), you might need to open a **second** terminal for the second port if the script only opens one.

## Manual Steps (If Script fails)

You need to turn 4 things on:

1.  **Backend Server** (Port 8000)
    ```cmd
    cd backend
    venv\Scripts\activate
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
    ```

2.  **Frontend Server** (Port 8080)
    ```cmd
    cd frontend
    python -m http.server 8080
    ```

3.  **Ngrok for Backend**
    ```cmd
    ngrok http 8000
    ```
    *   *Result*: You get a URL like `https://funny-poodle.ngrok-free.app` -> `localhost:8000`

4.  **Ngrok for Frontend**
    ```cmd
    ngrok http 8080
    ```
    *   *Result*: You get a URL like `https://silly-cat.ngrok-free.app` -> `localhost:8080`

## 🔗 How to Share the Link

You must combine the **Frontend URL** and the **Backend URL** so the app knows where to connect.

**Format:**
```text
[FRONTEND_NGROK_URL]/index.html?api=[BACKEND_NGROK_URL]
```

**Example:**
*   **Backend URL**: `https://api-123.ngrok-free.app` - Copy this from the backend ngrok window
*   **Frontend URL**: `https://site-456.ngrok-free.app` - Copy this from the frontend ngrok window

**Send this combined link to your friend:**
`https://site-456.ngrok-free.app/index.html?api=https://api-123.ngrok-free.app`

Your friend will be able to access your quiz generator from anywhere!
