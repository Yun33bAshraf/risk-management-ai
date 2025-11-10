import pandas as pd
import random
from datetime import datetime

# Sample IT project risks based on PMBOK, ISO 31000, and PRINCE2
risk_templates = [
    # Technical Risks
    {
        'title': 'Database performance degradation',
        'cause': 'Increasing data volume without optimization',
        'consequence': 'Slow application response times affecting user experience',
        'risk_type': 'Technical',
        'likelihood_range': (3, 5),
        'impact_range': (3, 5)
    },
    {
        'title': 'API integration failure',
        'cause': 'Third-party API changes without notice',
        'consequence': 'Critical features become unavailable',
        'risk_type': 'Technical',
        'likelihood_range': (2, 4),
        'impact_range': (4, 5)
    },
    {
        'title': 'Security vulnerability in authentication',
        'cause': 'Outdated security libraries',
        'consequence': 'Potential data breach and compliance violations',
        'risk_type': 'Technical',
        'likelihood_range': (2, 3),
        'impact_range': (5, 5)
    },
    {
        'title': 'Server infrastructure failure',
        'cause': 'Hardware malfunction or network issues',
        'consequence': 'System downtime and service interruption',
        'risk_type': 'Technical',
        'likelihood_range': (2, 3),
        'impact_range': (4, 5)
    },
    {
        'title': 'Code deployment errors',
        'cause': 'Insufficient testing in staging environment',
        'consequence': 'Production bugs affecting end users',
        'risk_type': 'Technical',
        'likelihood_range': (3, 4),
        'impact_range': (3, 4)
    },
    {
        'title': 'Legacy system compatibility issues',
        'cause': 'New software incompatible with existing systems',
        'consequence': 'Integration delays and additional development costs',
        'risk_type': 'Technical',
        'likelihood_range': (3, 5),
        'impact_range': (3, 4)
    },
    {
        'title': 'Cloud service outage',
        'cause': 'Provider infrastructure problems',
        'consequence': 'Application unavailability and data access issues',
        'risk_type': 'Technical',
        'likelihood_range': (2, 3),
        'impact_range': (4, 5)
    },
    {
        'title': 'Software licensing compliance',
        'cause': 'Unclear license terms or usage tracking',
        'consequence': 'Legal issues and unexpected costs',
        'risk_type': 'Technical',
        'likelihood_range': (2, 4),
        'impact_range': (3, 4)
    },
    
    # Organizational Risks
    {
        'title': 'Key developer resignation',
        'cause': 'Better opportunities or dissatisfaction',
        'consequence': 'Knowledge loss and project delays',
        'risk_type': 'Organizational',
        'likelihood_range': (3, 4),
        'impact_range': (4, 5)
    },
    {
        'title': 'Budget overrun',
        'cause': 'Underestimated project complexity',
        'consequence': 'Project scope reduction or cancellation',
        'risk_type': 'Organizational',
        'likelihood_range': (3, 5),
        'impact_range': (4, 5)
    },
    {
        'title': 'Inadequate team skills',
        'cause': 'New technology adoption without training',
        'consequence': 'Poor code quality and extended timelines',
        'risk_type': 'Organizational',
        'likelihood_range': (3, 4),
        'impact_range': (3, 4)
    },
    {
        'title': 'Poor stakeholder communication',
        'cause': 'Lack of regular updates and feedback loops',
        'consequence': 'Misaligned expectations and requirement changes',
        'risk_type': 'Organizational',
        'likelihood_range': (4, 5),
        'impact_range': (3, 4)
    },
    {
        'title': 'Schedule delays',
        'cause': 'Unrealistic timelines and scope creep',
        'consequence': 'Missed deadlines and client dissatisfaction',
        'risk_type': 'Organizational',
        'likelihood_range': (4, 5),
        'impact_range': (3, 5)
    },
    {
        'title': 'Resource allocation conflicts',
        'cause': 'Multiple projects competing for same resources',
        'consequence': 'Reduced productivity and delayed deliverables',
        'risk_type': 'Organizational',
        'likelihood_range': (3, 4),
        'impact_range': (3, 4)
    },
    {
        'title': 'Inadequate documentation',
        'cause': 'Time pressure and lack of documentation standards',
        'consequence': 'Maintenance difficulties and knowledge gaps',
        'risk_type': 'Organizational',
        'likelihood_range': (4, 5),
        'impact_range': (2, 3)
    },
    {
        'title': 'Team burnout',
        'cause': 'Excessive overtime and unrealistic deadlines',
        'consequence': 'Decreased productivity and increased errors',
        'risk_type': 'Organizational',
        'likelihood_range': (3, 4),
        'impact_range': (3, 4)
    },
    
    # External Risks
    {
        'title': 'Vendor service discontinuation',
        'cause': 'Third-party vendor goes out of business',
        'consequence': 'Need to find alternative solutions urgently',
        'risk_type': 'External',
        'likelihood_range': (2, 3),
        'impact_range': (4, 5)
    },
    {
        'title': 'Regulatory compliance changes',
        'cause': 'New data protection laws enacted',
        'consequence': 'System modifications and compliance costs',
        'risk_type': 'External',
        'likelihood_range': (3, 4),
        'impact_range': (3, 5)
    },
    {
        'title': 'Market competition pressure',
        'cause': 'Competitor releases similar product first',
        'consequence': 'Reduced market share and revenue impact',
        'risk_type': 'External',
        'likelihood_range': (3, 4),
        'impact_range': (3, 4)
    },
    {
        'title': 'Economic downturn',
        'cause': 'Market recession affecting client budgets',
        'consequence': 'Project cancellations and reduced funding',
        'risk_type': 'External',
        'likelihood_range': (2, 3),
        'impact_range': (4, 5)
    },
    {
        'title': 'Cybersecurity attack',
        'cause': 'External malicious actors targeting systems',
        'consequence': 'Data breach, system damage, and reputation loss',
        'risk_type': 'External',
        'likelihood_range': (2, 4),
        'impact_range': (5, 5)
    },
    {
        'title': 'Supply chain disruption',
        'cause': 'Global events affecting hardware availability',
        'consequence': 'Delayed infrastructure deployment',
        'risk_type': 'External',
        'likelihood_range': (2, 3),
        'impact_range': (3, 4)
    },
    {
        'title': 'Client requirement changes',
        'cause': 'Shifting business priorities or market conditions',
        'consequence': 'Scope creep and project timeline extension',
        'risk_type': 'External',
        'likelihood_range': (4, 5),
        'impact_range': (3, 4)
    },
    {
        'title': 'Technology obsolescence',
        'cause': 'Rapid advancement in competing technologies',
        'consequence': 'Product becomes outdated before completion',
        'risk_type': 'External',
        'likelihood_range': (2, 3),
        'impact_range': (3, 5)
    },
]

def generate_sample_risks(num_risks=20):
    """
    Generate sample risk data for testing.
    
    Args:
        num_risks (int): Number of risks to generate
    
    Returns:
        pandas.DataFrame: DataFrame with sample risks
    """
    risks = []
    
    # Select random risks from templates
    selected_templates = random.choices(risk_templates, k=num_risks)
    
    for template in selected_templates:
        # Generate random likelihood and impact within specified ranges
        likelihood = random.randint(*template['likelihood_range'])
        impact = random.randint(*template['impact_range'])
        risk_score = likelihood * impact
        
        risk = {
            'title': template['title'],
            'cause': template['cause'],
            'consequence': template['consequence'],
            'likelihood': likelihood,
            'impact': impact,
            'risk_type': template['risk_type'],
            'risk_score': risk_score
        }
        
        risks.append(risk)
    
    df = pd.DataFrame(risks)
    return df

def save_sample_data(filename='sample_risks.csv', num_risks=20):
    """
    Generate and save sample risk data to CSV file.
    
    Args:
        filename (str): Output filename
        num_risks (int): Number of risks to generate
    """
    df = generate_sample_risks(num_risks)
    df.to_csv(filename, index=False)
    print(f"Generated {num_risks} sample risks and saved to {filename}")
    print(f"\nSummary:")
    print(f"- Technical risks: {len(df[df['risk_type'] == 'Technical'])}")
    print(f"- Organizational risks: {len(df[df['risk_type'] == 'Organizational'])}")
    print(f"- External risks: {len(df[df['risk_type'] == 'External'])}")
    print(f"\nRisk Levels:")
    print(f"- High (15-25): {len(df[df['risk_score'] >= 15])}")
    print(f"- Medium (6-14): {len(df[(df['risk_score'] >= 6) & (df['risk_score'] < 15)])}")
    print(f"- Low (1-5): {len(df[df['risk_score'] < 6])}")
    print(f"\nFirst 5 risks:")
    print(df.head())

if __name__ == '__main__':
    # Generate sample data
    save_sample_data('sample_risks.csv', num_risks=25)
    
    # Also generate Excel version
    df = generate_sample_risks(25)
    df.to_excel('sample_risks.xlsx', index=False, engine='openpyxl')
    print(f"\nAlso saved as sample_risks.xlsx")