pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/weEQxuw/cicd-demo-app')
        string(name: 'GIT_BRANCH', defaultValue: 'master')
        booleanParam(name: 'RUN_TESTS', defaultValue: true)
        booleanParam(name: 'DEPLOY', defaultValue: false)
        string(name: 'APP_PORT', defaultValue: '18080')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout([$class: 'GitSCM',
                    branches: [[name: "*/${params.GIT_BRANCH}"]],
                    userRemoteConfigs: [[url: "${params.REPO_URL}"]]])
                script {
                    env.COMMIT_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    env.SHORT_SHA = env.COMMIT_SHA.substring(0, 7)
                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                    echo "Branch: ${params.GIT_BRANCH}"
                    echo "SHA: ${env.COMMIT_SHA}"
                    echo "Build: ${env.BUILD_NUMBER}"
                    echo "Image tag: student-app:${env.IMAGE_TAG}"
                }
            }
        }

        stage('Validate') {
            steps {
                script {
                    sh '''
                        for f in README.md requirements.txt Dockerfile Jenkinsfile; do
                            [ -f "$f" ] || { echo "Missing: $f"; exit 1; }
                        done
                        for d in src tests ansible; do
                            [ -d "$d" ] || { echo "Missing: $d"; exit 1; }
                        done
                    '''
                    if (!params.REPO_URL || !params.GIT_BRANCH) {
                        error 'REPO_URL and GIT_BRANCH cannot be empty'
                    }
                    def port = params.APP_PORT as int
                    if (port < 1024 || port > 65535) {
                        error "APP_PORT must be between 1024 and 65535, got: ${port}"
                    }
                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error 'DEPLOY=true is not allowed without RUN_TESTS=true'
                    }
                }
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    pip install flake8
                    flake8 src tests || true
                '''
            }
        }

        stage('Test') {
            when {
                expression { return params.RUN_TESTS }
            }
            steps {
                sh '''
                    pip install coverage
                    coverage run -m unittest discover -s tests -v
                    coverage xml -o coverage.xml
                '''
            }
        }

        stage('Build Image') {
            steps {
                sh '''
                    docker build -t student-app:${IMAGE_TAG} .
                    docker tag student-app:${IMAGE_TAG} student-app:latest
                '''
            }
        }

        stage('Deploy') {
            when {
                expression { return params.DEPLOY }
            }
            steps {
                sh '''
                    pip install ansible docker
                    ansible-playbook ansible/deploy.yml \
                        --extra-vars "image_tag=${IMAGE_TAG} APP_PORT=${params.APP_PORT}"
                '''
            }
        }

        stage('Verify') {
            when {
                expression { return params.DEPLOY }
            }
            steps {
                sh '''
                    curl --fail http://127.0.0.1:${params.APP_PORT}/health
                '''
            }
        }
    }

    post {
        success {
            echo 'BUILD SUCCESS'
            sh '''
                echo "Build: ${env.BUILD_NUMBER}" > build-info.txt
                echo "SHA: ${env.COMMIT_SHA}" >> build-info.txt
                echo "Branch: ${params.GIT_BRANCH}" >> build-info.txt
                echo "Image: student-app:${env.IMAGE_TAG}" >> build-info.txt
                echo "Port: ${params.APP_PORT}" >> build-info.txt
            '''
            archiveArtifacts artifacts: 'build-info.txt, coverage.xml', fingerprint: true
        }
        failure {
            echo 'BUILD FAILED'
        }
    }
}
