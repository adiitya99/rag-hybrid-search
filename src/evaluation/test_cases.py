TEST_CASES = [
    # Original answerable questions
    {
        "question": "How many annual leave days do employees receive?",
        "expected_source": "sample_policy.txt",
        "expected_answer": "18 days",
        "relevant_sources": ["sample_policy.txt"]
    },
    {
        "question": "Who approves leave requests?",
        "expected_source": "sample_policy.txt",
        "expected_answer": "Managers",
        "relevant_sources": ["sample_policy.txt"]
    },
    {
        "question": "How many days per week can employees work remotely?",
        "expected_source": "remote_work_policy.txt",
        "expected_answer": "3 days per week",
        "relevant_sources": ["remote_work_policy.txt"]
    },
    {
        "question": "Who approves remote work requests?",
        "expected_source": "remote_work_policy.txt",
        "expected_answer": "Department manager",
        "relevant_sources": ["remote_work_policy.txt"]
    },
    {
        "question": "What is the policy for unused annual leave?",
        "expected_source": "sample_policy.txt",
        "expected_answer": "carry-forward policy",
        "relevant_sources": ["sample_policy.txt"]
    },
    {
        "question": "What must employees attend while working remotely?",
        "expected_source": "remote_work_policy.txt",
        "expected_answer": "scheduled team meetings",
        "relevant_sources": ["remote_work_policy.txt"]
    },
    {
        "question": "What is the maximum number of remote working days per week?",
        "expected_source": "remote_work_policy.txt",
        "expected_answer": "3 days per week",
        "relevant_sources": ["remote_work_policy.txt"]
    },

    # Additional answerable questions: paraphrases
    {
        "question": "What is the annual leave entitlement for employees?",
        "expected_source": "sample_policy.txt",
        "expected_answer": "18 days",
        "relevant_sources": ["sample_policy.txt"]
    },
    {
        "question": "What is the weekly limit for working from home?",
        "expected_source": "remote_work_policy.txt",
        "expected_answer": "3 days per week",
        "relevant_sources": ["remote_work_policy.txt"]
    },
    {
        "question": "Which manager must approve a request to work remotely?",
        "expected_source": "remote_work_policy.txt",
        "expected_answer": "Department manager",
        "relevant_sources": ["remote_work_policy.txt"]
    },
    {
        "question": "What meetings are mandatory for remote employees?",
        "expected_source": "remote_work_policy.txt",
        "expected_answer": "scheduled team meetings",
        "relevant_sources": ["remote_work_policy.txt"]
    },

    # Original unanswerable questions
    {
        "question": "What is the maternity leave policy?",
        "expected_source": None,
        "expected_answer": None,
        "relevant_sources": []
    },
    {
        "question": "How many casual leave days do employees receive?",
        "expected_source": None,
        "expected_answer": None,
        "relevant_sources": []
    },
    {
        "question": "How many unused annual leave days can employees carry forward?",
        "expected_source": None,
        "expected_answer": None,
        "relevant_sources": ["sample_policy.txt"]
    },
    {
        "question": "Which programming language is best for game development?",
        "expected_source": None,
        "expected_answer": None,
        "relevant_sources": []
    },

    # Additional unanswerable questions: missing details
    {
        "question": "Does the annual leave policy specify a maximum carry-forward balance?",
        "expected_source": None,
        "expected_answer": None,
        "relevant_sources": ["sample_policy.txt"]
    },
    {
        "question": "Can remote employees work flexible hours?",
        "expected_source": None,
        "expected_answer": None,
        "relevant_sources": ["remote_work_policy.txt"]
    },
    {
        "question": "Which software should employees use for remote meetings?",
        "expected_source": None,
        "expected_answer": None,
        "relevant_sources": []
    },

    # Multi-part answerable questions
    {
        "question": "How frequently is company data backed up, and what security measures are required for company laptops?",
        "expected_source": None,
        "expected_sources": ["it_department_policy.txt"],
        "expected_answers": [
            "24 hours",
            "full-disk encryption",
            "lock their computers"
        ],
        "relevant_sources": ["it_department_policy.txt"]
    },
    {
        "question": "What are the password requirements, and how often must employees change their passwords?",
        "expected_source": None,
        "expected_sources": ["it_department_policy.txt"],
        "expected_answers": [
            "12 characters",
            "uppercase letters",
            "lowercase letters",
            "numbers",
            "special characters",
            "90 days"
        ],
        "relevant_sources": ["it_department_policy.txt"]
    },
    {
        "question": "What approval is required before installing software, and what restrictions apply to software downloads?",
        "expected_source": None,
        "expected_sources": ["it_department_policy.txt"],
        "expected_answers": [
            "IT department approval",
            "licensed and company-approved software",
            "untrusted websites"
        ],
        "relevant_sources": ["it_department_policy.txt"]
    }
]
