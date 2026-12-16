pipeline {
  agent any
  stages {
    stage('A11yAudit') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
