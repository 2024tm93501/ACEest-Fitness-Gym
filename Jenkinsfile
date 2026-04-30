pipeline {
    agent any

    environment {
        // Replace 2024tm93501 with your actual Docker Hub username
        DOCKER_HUB_REPO = "2024tm93501/aceest-fitness"
        IMAGE_TAG        = "${env.BUILD_NUMBER}"
        K8S_NAMESPACE    = "aceest"
        K8S_DEPLOYMENT   = "aceest-rolling"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log --oneline -5'
                echo "Building commit: ${env.GIT_COMMIT?.take(8)}"
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Test') {
            steps {
                sh '''
                    pytest tests/ -v \
                        --cov=app \
                        --cov=business_logic \
                        --cov-report=xml:coverage.xml \
                        --junitxml=test-results.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'test-results.xml'
                }
            }
        }

        stage('SonarQube Analysis') {
            steps {
                withSonarQubeEnv('SonarQube') {
                    sh 'sonar-scanner'
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${DOCKER_HUB_REPO}:${IMAGE_TAG} ."
                sh "docker tag  ${DOCKER_HUB_REPO}:${IMAGE_TAG} ${DOCKER_HUB_REPO}:latest"
                echo "Built image: ${DOCKER_HUB_REPO}:${IMAGE_TAG}"
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh 'echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin'
                    sh "docker push ${DOCKER_HUB_REPO}:${IMAGE_TAG}"
                    sh "docker push ${DOCKER_HUB_REPO}:latest"
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh "kubectl apply -f k8s/namespace.yaml"
                sh "kubectl apply -f k8s/configmap.yaml"
                sh "kubectl apply -f k8s/pvc.yaml"
                sh "kubectl apply -f k8s/05-rolling/"
                sh """
                    kubectl set image deployment/${K8S_DEPLOYMENT} \
                        aceest=${DOCKER_HUB_REPO}:${IMAGE_TAG} \
                        -n ${K8S_NAMESPACE}
                """
                sh """
                    kubectl rollout status deployment/${K8S_DEPLOYMENT} \
                        -n ${K8S_NAMESPACE} \
                        --timeout=120s
                """
            }
        }

    }

    post {
        success {
            echo "Pipeline succeeded. Deployed ${DOCKER_HUB_REPO}:${IMAGE_TAG} to Kubernetes."
        }
        failure {
            echo "Pipeline failed — attempting rollback."
            sh "kubectl rollout undo deployment/${K8S_DEPLOYMENT} -n ${K8S_NAMESPACE} || true"
        }
        always {
            sh 'docker logout || true'
        }
    }
}
