# 1. CLONE THE REPOSITORY
echo "Cloning the repository..."
git clone [URL_YOUR_REPOSITORY]
cd [directory-name-of-the-repository]

# 2. CONDA ENVIRONMENT SETUP
echo "Setting up Conda environment..."
# Create a new environment named 'lyria-mvp' with Python 3.9
conda create -n lyria-mvp python=3.9 -y

# Activate the new environment
conda activate lyria-mvp

# 3. INSTALL DEPENDENCIES
echo "Installing Python dependencies from requirements.txt..."
# Dependencies include 'streamlit' and 'websockets'
pip install -r requirements.txt

# 4. CONFIGURE API KEY
echo "WARNING: You must set the GOOGLE_API_KEY environment variable."
echo "The application requires this key to connect to the Lyria WebSocket API."
echo "Example: export GOOGLE_API_KEY=\"[YOUR_API_KEY_HERE]\""
# NOTE: The app checks for GOOGLE_API_KEY in the environment
export GOOGLE_API_KEY="[PASTE_YOUR_ACTUAL_API_KEY_HERE]"

# 5. RUN THE STREAMLIT APPLICATION
echo "Starting the Streamlit application..."
# The main application file is 'app.py'
streamlit run app.py
# This will open the application in your web browser.
