# Oracle SQL Setup in Cursor

## Step 1: Install Extensions in Cursor

1. Open Extensions panel: `Cmd+Shift+X` (Mac) or `Ctrl+Shift+X` (Windows/Linux)
2. Search and install:
   - **SQLTools** (by Matheus Teixeira)
   - **SQLTools Oracle** (Oracle driver)

## Step 2: Install Oracle Instant Client

### For macOS:

1. **Download Oracle Instant Client:**
   - For Apple Silicon (M1/M2/M3): https://www.oracle.com/database/technologies/instant-client/macos-arm64-downloads.html
   - For Intel Macs: https://www.oracle.com/database/technologies/instant-client/macos-intel-x86-downloads.html
   - Download the "Basic Package" (ZIP file)

2. **Extract and Install:**
   ```bash
   # Create directory
   mkdir -p ~/oracle/instantclient_21_1
   
   # Extract the downloaded ZIP file to this directory
   # Then create a symlink (if needed)
   cd ~/oracle/instantclient_21_1
   ```

3. **Set Environment Variables:**
   Add to your `~/.zshrc` or `~/.bash_profile`:
   ```bash
   export ORACLE_HOME=$HOME/oracle/instantclient_21_1
   export DYLD_LIBRARY_PATH=$ORACLE_HOME:$DYLD_LIBRARY_PATH
   export PATH=$ORACLE_HOME:$PATH
   ```

4. **Reload shell:**
   ```bash
   source ~/.zshrc  # or source ~/.bash_profile
   ```

### For Windows:

1. Download from: https://www.oracle.com/database/technologies/instant-client/winx64-64-downloads.html
2. Extract to `C:\oracle\instantclient_21_1`
3. Add to System Environment Variables:
   - `ORACLE_HOME=C:\oracle\instantclient_21_1`
   - Add `C:\oracle\instantclient_21_1` to `PATH`

### For Linux:

1. Download from: https://www.oracle.com/database/technologies/instant-client/linux-x86-64-downloads.html
2. Extract to `/opt/oracle/instantclient_21_1`
3. Install required libraries:
   ```bash
   sudo apt-get install libaio1  # Ubuntu/Debian
   # or
   sudo yum install libaio        # CentOS/RHEL
   ```
4. Set environment variables in `~/.bashrc`:
   ```bash
   export ORACLE_HOME=/opt/oracle/instantclient_21_1
   export LD_LIBRARY_PATH=$ORACLE_HOME:$LD_LIBRARY_PATH
   export PATH=$ORACLE_HOME:$PATH
   ```

## Step 3: Configure Connection in Cursor

1. **Open SQLTools:**
   - Click the SQLTools icon in the sidebar (or `Cmd+Shift+P` → "SQLTools: Add New Connection")

2. **Add Oracle Connection:**
   - Click "Add New Connection"
   - Select "Oracle" as the driver
   - Fill in connection details:
     ```
     Connection Name: My Oracle DB
     Server Address: your-oracle-server.com (or IP)
     Port: 1521 (default Oracle port)
     Database: your_database_name (or SID/Service Name)
     Username: your_username
     Password: your_password
     ```
   - For TNS connection (if using tnsnames.ora):
     - Set `TNS Connection String` instead of Server/Port

3. **Test Connection:**
   - Click "Test Connection" to verify
   - If successful, click "Save Connection"

## Step 4: Using Oracle SQL in Cursor

1. **Open SQL File:**
   - Create a new file with `.sql` extension
   - Or open existing SQL files

2. **Run Queries:**
   - Select your connection from SQLTools sidebar
   - Write SQL queries in the editor
   - Right-click → "Run Selected Query" or use `Cmd+E` (Mac) / `Ctrl+E` (Windows/Linux)
   - Or use the "Run Query" button in SQLTools panel

3. **View Results:**
   - Results appear in the SQLTools Results panel
   - Can export to CSV, JSON, etc.

## Troubleshooting

### "ORA-12154: TNS:could not resolve the connect identifier"
- Check your connection string format
- Verify TNS names if using TNS connection
- Ensure Oracle Instant Client is properly installed

### "libclntsh.dylib not found" (macOS)
- Ensure `DYLD_LIBRARY_PATH` includes Oracle Instant Client path
- Restart Cursor after setting environment variables

### "libclntsh.so not found" (Linux)
- Ensure `LD_LIBRARY_PATH` includes Oracle Instant Client path
- Verify library files exist in Instant Client directory

### Connection Timeout
- Verify firewall settings
- Check if Oracle server is accessible
- Verify port number (default is 1521)

## Alternative: Using Python with Oracle (for your MLOPS project)

If you want to connect to Oracle from your Python code, you can use:

```bash
pip install cx_Oracle
# or
pip install oracledb  # Oracle's newer driver
```

Then in your code:
```python
import oracledb

connection = oracledb.connect(
    user="your_username",
    password="your_password",
    dsn="your_server:1521/your_service_name"
)
```

## Quick Reference

- **SQLTools Command Palette:** `Cmd+Shift+P` → "SQLTools"
- **Run Query:** `Cmd+E` (Mac) or `Ctrl+E` (Windows/Linux)
- **New Connection:** SQLTools sidebar → "+" button
- **Switch Connection:** SQLTools sidebar → Select connection




