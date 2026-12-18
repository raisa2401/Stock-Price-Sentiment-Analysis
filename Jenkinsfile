pipeline {
    agent any

    parameters {
        booleanParam(name: 'ASK_APPROVAL', defaultValue: false, description: 'Pause for release approval')
    }

    triggers {
        pollSCM('H/5 * * * *')
    }

    stages {
        stage('Setup') {
            steps {
                bat 'python -m venv .venv'
                bat '.venv\\Scripts\\python -m pip install -r requirements.txt -r requirements-dev.txt'
            }
        }
        stage('Test') {
            steps {
                bat '.venv\\Scripts\\python -m pytest --junitxml=test-results.xml'
            }
        }
        stage('Approval') {
            when {
                expression { params.ASK_APPROVAL }
            }
            steps {
                input message: 'Approve this release?'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
        }
    }
}