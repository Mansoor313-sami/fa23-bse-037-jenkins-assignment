pipeline {
    // The Controller has 0 executors, so every stage runs on this Agent.
    agent { label 'fa23-bse-037-linux' }

    triggers {
        // Ask GitHub for new commits about every two minutes.
        pollSCM('H/2 * * * *')
    }

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 10, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        REPORT_RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    def source = checkout scm
                    env.GIT_COMMIT = source.GIT_COMMIT
                    env.GIT_BRANCH = source.GIT_BRANCH
                    env.GIT_URL = source.GIT_URL
                }
                sh 'git log -1 --oneline'
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    rm -rf reports && mkdir reports
                    {
                        echo "Job name     : $JOB_NAME"
                        echo "Build number : $BUILD_NUMBER"
                        echo "Agent name   : $NODE_NAME"
                        echo "Container    : $(hostname)"
                        echo "Workspace    : $WORKSPACE"
                        echo "Commit       : $GIT_COMMIT"
                        echo "Python       : $(python3 --version)"
                        echo "Node.js      : $(node --version)"
                    } | tee reports/environment.txt
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --disable-pip-version-check -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                // A failed test marks the build FAILED, but the report stages still run.
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''#!/bin/bash
                        set -o pipefail
                        node tests/run.mjs 2>&1 | tee reports/test-output.txt
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '.venv/bin/python scripts/generate_report.py'
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'reports/*', fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh '.venv/bin/python scripts/send_report.py'
            }
        }
    }

    post {
        always {
            echo "Build #${env.BUILD_NUMBER} finished on ${env.NODE_NAME}: ${currentBuild.currentResult}"
        }
    }
}
