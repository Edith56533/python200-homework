# Part 1: Cloud Concepts

## Question 1

Cloud computing uses a pay-as-you-go model where you rent computing resources instead of buying and maintaining your own servers. This allows you to pay for what you need and adjust your resources as needed.

## Question 2

Vertical scaling means increasing the power of an existing machine, such as adding more RAM to process a large dataset. Horizontal scaling means adding more machines to divide the workload, such as handling increased website traffic.

- Scenario 1: Horizontal scaling because multiple machines can help handle the sudden increase in users.
- Scenario 2: Vertical scaling because the existing machine needs a faster GPU and more RAM.
- Scenario 3: Horizontal scaling because the files can be processed across multiple machines.

## Question 3

- Gmail: SaaS, because it is a complete application that users can access without managing infrastructure.
- Azure Virtual Machines: IaaS, because users rent virtual machines and manage their own operating system and software.
- AWS S3: IaaS, because it provides storage infrastructure without requiring users to own physical storage.
- GitHub Codespaces: PaaS, because it provides a managed development environment where developers can focus on their code.
- Snowflake: SaaS, because it provides a fully managed data and analytics platform.
- Supabase: BaaS, because it provides a ready-to-use backend with a database, authentication, and storage.

### Service Models

- IaaS (Infrastructure as a Service): Provides basic computing resources. With Azure Virtual Machines, I would manage the operating system, software, and configuration.
- PaaS (Platform as a Service): Provides a managed environment for running applications. With Azure App Service, I would manage my code and configuration.
- SaaS (Software as a Service): Provides a complete application. With Gmail, I would only need to manage my account, settings, and data.

## Question 4

Managed data platforms like Snowflake and Databricks run on top of cloud infrastructure and simplify data processing and analysis. They reduce setup and maintenance but may cost more and offer less flexibility than using a cloud provider directly.

## Question 5

The cloud may not be the best option when a dataset fits comfortably on a local machine and does not require much computing power. Local processing can be faster and cheaper, especially when building an initial prototype.

# Part 2: Cloud Landscape

## Question 1

- AWS: Offers the widest range of cloud services and is commonly used by businesses of all sizes.
- GCP: Specializes in data analytics and machine learning, making it useful for organizations that work with large amounts of data.
- Azure: Integrates well with Microsoft products and is commonly used by government agencies and large organizations.

## Question 2

- Access: Supabase allows students to create free accounts without waiting for organizational approval or invitations.
- Educational fit: Supabase uses a relational database, which teaches SQL and structured data skills that can be used in many data-related jobs.
- Pipeline coherence: Supabase allows raw and enriched data to be stored in related tables, making the pipeline easier to understand and troubleshoot.

Reflection: I think it is more important to choose a tool based on the project's needs, cost, and ease of use than to choose one simply because it is popular.

## Question 3

- Scenario 1: Object storage — AWS S3.
- Scenario 2: Compute — AWS EC2 with a GPU instance.
- Scenario 3: Serverless compute — AWS Lambda.
- Scenario 4: LLM API — AWS Bedrock.

## Question 4

I would create a healthcare analytics project that uses anonymized patient appointment data to identify trends in wait times and missed appointments.

I would use Supabase to store the structured data, Google BigQuery to analyze trends, and AWS Lambda to automate data processing.

Using one provider could simplify billing, security, and maintenance. However, I would lose the flexibility to choose the services that best fit each part of the project.

