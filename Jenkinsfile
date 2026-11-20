pipeline {
	agent any

	parameters {
		string(name: 'REPO_URL', defaultValue: 'https://github.com/weEQxuw/cicd-demo-app')
		string(name: 'GIT_BRANCH', defaultValue: 'master')
		booleanParam(name: 'RUN_TESTS', defaultValue: true)
	}

	stages {
		stage('Checkout') {
			steps {
				checkout([$class: 'GitSCM',
					branches: [[name: "*/${params.GIT_BRANCH}"]],
					userRemoteConfigs: [[url: "${params.REPO_URL}"]]])
				script {
					env.COMMIT_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
					echo "Branch: ${params.GIT_BRANCH}, SHA: ${env.COMMIT_SHA}"
				}
			}
		}

		stage('Validate') {
			steps {
				sh '''
				for f in README.md requirements.txt; do
                        [ -f "$f" ] || { echo "Missing: $f"; exit 1; }
                    done
                    for d in src tests; do
                        [ -d "$d" ] || { echo "Missing: $d"; exit 1; }
                    done
                '''			
			}
		}

		stage('Test') {
			when { expression { return params.RUN_TESTS } }
			steps {
				sh 'python3 -m unittest discover -s tests -v'
			}
		}

		stage('Build') {
			steps {
				sh """
					echo "Build: ${env.BUILD_NUMBER}" > build-info.txt
					echo "SHA: ${env.COMMIT_SHA}" >> build-info.txt
					tar -czf app.tar.gz src tests README.md requirements.txt build-info.txt
				"""
			}
		}
		
		stage('Archive') {
			steps {
				archiveArtifacts artifacts: 'app.tar.gz', fingerprint: true
			}
		}
	}

	post {
		success { echo 'BUILD SUCCESS' }
		failure { echo 'BUILD FAILED' }
	}
}
	
