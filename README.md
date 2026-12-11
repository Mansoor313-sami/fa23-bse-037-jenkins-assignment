# Assignment Submission Portal with Jenkins CI

CSC418 DevOps for Cloud Computing, Assignment 03
Mansoor Ahmad, FA23-BSE-037

The Midterm assignment portal, tested by Jenkins instead of GitHub Actions. A Jenkins
Controller schedules the work and a separate Agent container runs it. After every build,
passed or failed, a JSON report is archived in Jenkins and sent to a Flask receiver on the
host computer.

```text
git push -> GitHub <- SCM polling - Controller -> Agent -> tests -> JSON report -> Flask receiver
                                    (Docker)     (Docker)                          (host, port 5001)
```

## Project files

| Path | Purpose |
| --- | --- |
| `web/` | Portal page, validation and browser storage |
| `tests/run.mjs` | Eight automated tests of the portal code |
| `Jenkinsfile` | The seven pipeline stages |
| `scripts/generate_report.py` | Builds the JSON report from the real test results |
| `scripts/send_report.py` | Sends the report to the receiver |
| `receiver/receiver.py` | Flask report receiver |
| `jenkins/compose.yaml` | Controller and Agent containers, limits, volumes and network |
| `jenkins/agent/Dockerfile` | Agent image with Python and Node.js |

## Requirements

Docker Desktop with the WSL 2 backend, Python 3.11+, Node.js 22+ and Git.

## 1. Run the portal and the tests

```powershell
npm.cmd start      # http://127.0.0.1:4173
npm.cmd test
```

The portal is a static page. Submissions are kept in the browser's localStorage.

## 2. Start the report receiver

Run it on the computer itself, not in Docker, and keep the window open.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python receiver\receiver.py
```

It listens on `0.0.0.0:5001`. Reports are saved in `receiver/received-reports/`. The newest is
`test-report.json`, and each build also keeps its own `build-<number>-<status>.json`. The receiver
has no login, so use it only on a trusted network.

## 3. Start the Jenkins Controller

```powershell
cd jenkins
docker compose up -d controller
docker exec fa23-bse-037-jenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword
```

1. Open http://localhost:8081 and enter the password printed above.
2. Click **Install suggested plugins**, then create the admin user.
3. Keep the Jenkins URL as `http://localhost:8081/`.
4. Open **Manage Jenkins > Nodes > Built-In Node > Configure**, set **Number of executors** to `0`, and save.

## 4. Connect the Agent

1. Open **Manage Jenkins > Nodes > New Node**. Enter `fa23-bse-037-linux`, choose **Permanent Agent**, and click **Create**.
2. Set these values and save:
   - Number of executors: `1`
   - Remote root directory: `/home/jenkins/agent`
   - Labels: `fa23-bse-037-linux`
   - Usage: Only build jobs with label expressions matching this node
   - Launch method: Launch agent by connecting it to the controller
3. Open the new node and copy the secret from its page.
4. Copy `jenkins/.env.example` to `jenkins/.env` and paste the secret after `JENKINS_AGENT_SECRET=`. Git ignores this file.
5. Start the Agent:

```powershell
docker compose up -d --build agent
docker logs fa23-bse-037-jenkins-agent
```

The log should end with `Connected`.

## 5. Create the pipeline job

1. Click **New Item**, enter `fa23-bse-037-assignment-pipeline`, choose **Pipeline**, and click **OK**.
2. Under **Triggers**, select **Poll SCM** and enter `H/2 * * * *`.
3. Under **Pipeline**, choose **Pipeline script from SCM** and **Git**. Enter this repository's URL, branch `*/main`, and script path `Jenkinsfile`.
4. Save and click **Build Now** once. Later pushes to `main` start builds automatically within about two minutes.

## Pipeline stages

1. **Checkout** gets the revision from GitHub.
2. **Environment Check** prints the job name, build number and Agent name.
3. **Install Dependencies** installs `requirements.txt` in a virtual environment.
4. **Test** runs `tests/run.mjs`. A failed test marks the build FAILED.
5. **Generate Report** writes `reports/test-report.json` from the actual results.
6. **Archive Artifacts** saves everything in `reports/` with the build.
7. **Send Report** posts the JSON to `http://host.docker.internal:5001/report`.

Stages 5 to 7 still run after a failed test.

## Demonstrate the Agent queue

```powershell
docker stop fa23-bse-037-jenkins-agent    # the Controller keeps running
# Click Build Now: the build waits in the queue because the Agent is offline
docker start fa23-bse-037-jenkins-agent   # the waiting build runs
docker stats --no-stream fa23-bse-037-jenkins-controller fa23-bse-037-jenkins-agent
```

## Stop

```powershell
docker compose stop
```

The named volumes keep the Jenkins data and Agent workspace for the next start.
