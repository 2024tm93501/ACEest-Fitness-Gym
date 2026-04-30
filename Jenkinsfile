pipeline {
    agent any

    environment {
        DOCKER_HUB_REPO = "2024tm93501/aceest-fitness"
        IMAGE_TAG        = "${env.BUILD_NUMBER}"
        K8S_NAMESPACE    = "aceest"
        K8S_DEPLOYMENT   = "aceest-rolling"
        SONAR_HOST_URL   = "http://host.docker.internal:9000"
        SONAR_TOKEN      = "sqa_69b8f978d373553bb26bb4f7000d289cc326e9bc"
        KUBECONFIG       = "/var/jenkins_home/.kube/config"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log --oneline -5'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    . venv/bin/activate
                    python3 -m pytest tests/ -v \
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
                sh '''
                    docker run --rm \
                        -e SONAR_HOST_URL="${SONAR_HOST_URL}" \
                        -e SONAR_TOKEN="${SONAR_TOKEN}" \
                        -v "${WORKSPACE}":/usr/src \
                        sonarsource/sonar-scanner-cli \
                        -Dsonar.projectKey=aceest-fitness \
                        -Dsonar.sources=. \
                        -Dsonar.inclusions=app.py,business_logic.py \
                        -Dsonar.python.coverage.reportPaths=coverage.xml \
                        -Dsonar.working.directory=/tmp/.scannerwork
                '''
            }
        }

        stage('Quality Gate') {
            steps {
                script {
                    def status = sh(
                        script: """
                            curl -s -u ${SONAR_TOKEN}: \
                                "${SONAR_HOST_URL}/api/qualitygates/project_status?projectKey=aceest-fitness" \
                            | grep -o '"status":"[^"]*"' | head -1 | cut -d'"' -f4
                        """,
                        returnStdout: true
                    ).trim()
                    echo "Quality Gate status: ${status}"
                    if (status == 'ERROR') {
                        error "Quality Gate failed"
                    }
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${DOCKER_HUB_REPO}:${IMAGE_TAG} ."
                sh "docker tag ${DOCKER_HUB_REPO}:${IMAGE_TAG} ${DOCKER_HUB_REPO}:latest"
                echo "Built: ${DOCKER_HUB_REPO}:${IMAGE_TAG}"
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
                sh "kubectl apply -f k8s/namespace.yaml --kubeconfig=${KUBECONFIG}"
                sh "kubectl apply -f k8s/configmap.yaml --kubeconfig=${KUBECONFIG}"
                sh "kubectl apply -f k8s/pvc.yaml       --kubeconfig=${KUBECONFIG}"
                sh "kubectl apply -f k8s/05-rolling/    --kubeconfig=${KUBECONFIG}"
                sh """
                    kubectl set image deployment/${K8S_DEPLOYMENT} \
                        aceest=${DOCKER_HUB_REPO}:${IMAGE_TAG} \
                        -n ${K8S_NAMESPACE} \
                        --kubeconfig=${KUBECONFIG}
                """
                sh """
                    kubectl rollout status deployment/${K8S_DEPLOYMENT} \
                        -n ${K8S_NAMESPACE} \
                        --kubeconfig=${KUBECONFIG} \
                        --timeout=120s
                """
            }
        }
    }

    post {
        success {
            echo "Pipeline succeeded. Image: ${DOCKER_HUB_REPO}:${IMAGE_TAG}"
        }
        failure {
            sh "kubectl rollout undo deployment/${K8S_DEPLOYMENT} -n ${K8S_NAMESPACE} --kubeconfig=${KUBECONFIG} || true"
        }
        always {
            sh 'docker logout || true'
        }
    }
}
