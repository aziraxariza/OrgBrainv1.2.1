"""Deterministic Havn seed data for the OrgBrain demo environment."""
from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.config import settings
from app.core.security import hash_password
from app.models.employee import Employee
from app.models.organization import Organization
from app.models.project import Project, ProjectStatus
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.team import Team, TeamMembership
from app.models.user import User, UserRole

EMPLOYEES = [
    ("Maya Patel", "CEO", "Executive", ["fundraising", "strategy", "leadership"]),
    ("Jon Bell", "Engineering Lead", "Engineering", ["architecture", "python", "typescript"]),
    ("Sarah Chen", "Senior Software Engineer", "Engineering", ["react", "typescript", "design-systems"]),
    ("Luis Romero", "Senior Software Engineer", "Engineering", ["python", "fastapi", "postgres"]),
    ("Aisha Williams", "Software Engineer", "Engineering", ["react", "graphql", "testing"]),
    ("Noah Kim", "Software Engineer", "Engineering", ["python", "ml-engineering", "pandas"]),
    ("Priya Nair", "Software Engineer", "Engineering", ["typescript", "node", "api-design"]),
    ("Ethan Brooks", "Software Engineer", "Engineering", ["react-native", "ios", "android"]),
    ("Sofia Martinez", "Software Engineer", "Engineering", ["go", "distributed-systems", "redis"]),
    ("Caleb Johnson", "Software Engineer", "Engineering", ["python", "security", "postgres"]),
    ("Nina Shah", "Product Manager", "Product", ["product-strategy", "discovery", "analytics"]),
    ("Milo Thompson", "Product Designer", "Design", ["figma", "ux-research", "prototyping"]),
    ("Grace Okafor", "Brand Designer", "Design", ["brand", "figma", "motion"]),
    ("Owen Wright", "Growth Marketing Manager", "Marketing", ["growth", "content", "seo"]),
    ("Leila Haddad", "Product Marketing Manager", "Marketing", ["positioning", "launches", "copywriting"]),
    ("Marcus Green", "Account Executive", "Sales", ["enterprise-sales", "crm", "negotiation"]),
    ("Hana Suzuki", "Account Executive", "Sales", ["saas-sales", "outreach", "demos"]),
    ("Riley Adams", "People Operations Manager", "Operations", ["recruiting", "people-ops", "culture"]),
    ("Diego Santos", "DevOps Engineer", "Infrastructure", ["aws", "kubernetes", "terraform"]),
    ("Emma Wilson", "Support Specialist", "Support", ["customer-success", "debugging", "documentation"]),
    ("Amara Okoye", "Support Specialist", "Support", ["onboarding", "zendesk", "troubleshooting"]),
    ("Liam Foster", "Engineering Intern", "Engineering", ["react", "typescript"]),
    ("Zoe Nguyen", "Data Intern", "Engineering", ["sql", "data-analysis"]),
    ("Arjun Mehta", "ML Intern", "Engineering", ["python", "ml-engineering"]),
    ("Isla Morgan", "Design Intern", "Design", ["figma", "user-research"]),
    ("Theo Martin", "Operations Intern", "Operations", ["process-design", "notion"]),
    ("Kira Ivanova", "Marketing Intern", "Marketing", ["social", "content"]),
    ("Sam Rivera", "Sales Intern", "Sales", ["research", "crm"]),
    ("Yara Ali", "Support Intern", "Support", ["documentation", "customer-success"]),
    ("Ben Carter", "Security Intern", "Infrastructure", ["security", "linux"]),
]

PROJECTS = [
    ("Core Platform Development", "Stabilize the Havn workspace, permissions, and execution intelligence foundation.", "active", 1),
    ("Mobile App Launch", "Ship the iOS and Android companion experience for distributed teams.", "active", 10),
    ("AI Feature Integration", "Add grounded natural-language answers and proactive execution insights.", "at_risk", 2),
    ("Infrastructure Upgrade", "Move production workloads to a more observable and resilient platform.", "active", 18),
    ("Customer Onboarding Portal", "Create a guided onboarding experience for new Havn workspaces.", "active", 11),
    ("Analytics Dashboard", "Give operators clear visibility into delivery, workload, and adoption trends.", "completed", 4),
    ("Security Audit & Compliance", "Close the audit plan and prepare Havn for enterprise procurement reviews.", "at_risk", 8),
]
TASK_NAMES = {
    "Core Platform Development": ["Define workspace permissions", "Implement tenant isolation", "Add task dependency editor", "Build project overview API", "Create workload calculation", "Add activity timeline", "Refine dashboard KPIs", "Implement bulk task filters", "Add keyboard navigation", "Create project archive flow", "Improve error boundaries", "Add audit event model", "Write API contract tests", "Optimize project queries", "Create empty states", "Add CSV export", "Review accessibility", "Document platform architecture", "Run performance pass", "Release candidate review"],
    "Mobile App Launch": ["Finalize navigation map", "Build authentication flow", "Implement task list", "Add offline cache", "Create push notification settings", "Build project detail view", "Add task status updates", "Implement deep links", "Add biometric unlock", "Create mobile analytics events", "Polish loading states", "Run device QA matrix", "Prepare App Store metadata", "Fix launch blockers", "Coordinate beta rollout"],
    "AI Feature Integration": ["Define answer intent taxonomy", "Build grounded context assembler", "Add project progress answers", "Add workload answers", "Add blocked-task answers", "Implement critical path summary", "Create chat history contract", "Add response confidence score", "Evaluate answer fixtures", "Add prompt safety guardrails", "Instrument latency metrics", "Run stakeholder acceptance"],
    "Infrastructure Upgrade": ["Inventory production services", "Create Terraform baseline", "Configure staging cluster", "Add database backups", "Centralize application logs", "Set SLO alerts", "Run failover rehearsal", "Publish operations runbook"],
    "Customer Onboarding Portal": ["Map onboarding journey", "Design workspace setup", "Build invite flow", "Create checklist API", "Add sample project template", "Implement progress tracking", "Write onboarding emails", "Add help center links", "Run pilot with design partners", "Measure activation funnel"],
    "Analytics Dashboard": ["Define activation events", "Create metrics model", "Build adoption charts", "Add weekly digest query", "Validate data freshness", "Document metric definitions", "Present dashboard to leadership", "Release analytics v1"],
    "Security Audit & Compliance": ["Scope SOC 2 evidence", "Rotate service credentials", "Review access permissions", "Patch dependency vulnerabilities", "Document incident response", "Complete vendor questionnaire", "Run final control review"],
}


def generate_organization(db: Session, org_name: str = "Havn", admin_email: str = "admin@havn.com", admin_password: str | None = None, n_employees: int | None = None, n_projects: int | None = None, n_tasks: int | None = None) -> Organization:
    if n_employees not in (None, 30) or n_projects not in (None, 7) or n_tasks not in (None, 80):
        raise ValueError("Havn seed data is fixed at 30 employees, 7 projects, and 80 tasks")
    org = Organization(name="Havn", slug="havn")
    db.add(org); db.flush()
    # Demo credentials are supplied explicitly through environment configuration.
    if not admin_password:
        raise ValueError("Set DEMO_ADMIN_PASSWORD before running the synthetic seed")
    db.add(User(tenant_id=org.organization_id, email=admin_email, hashed_password=hash_password(admin_password), full_name="Havn Admin", role=UserRole.ADMIN))
    employees = []
    for idx, (name, role, department, skills) in enumerate(EMPLOYEES):
        manager = None if idx == 0 else (1 if department in {"Engineering", "Infrastructure"} else 0)
        employees.append(Employee(tenant_id=org.organization_id, name=name, email=f"{name.lower().replace(' ', '.')}@havn.com", department=department, role=role, manager_id=None, skills=skills, available_hours_per_week=40, current_workload_hours=0, is_active=True, hire_date=date(2022 + idx % 4, 1 + idx % 10, 5 + idx % 20)))
        db.add(employees[-1]); db.flush()
        if manager is not None and idx > 1:
            employees[-1].manager_id = employees[manager].employee_id
    for department in sorted({e[2] for e in EMPLOYEES}):
        members = [e for e in employees if e.department == department]
        team = Team(tenant_id=org.organization_id, name=f"{department} · Havn", lead_employee_id=members[0].employee_id)
        db.add(team); db.flush()
        for member in members: db.add(TeamMembership(tenant_id=org.organization_id, team_id=team.team_id, employee_id=member.employee_id))
    db.flush()
    projects = []
    for idx, (name, description, status, lead_idx) in enumerate(PROJECTS):
        project = Project(tenant_id=org.organization_id, name=name, description=description, lead_employee_id=employees[lead_idx].employee_id, start_date=date(2026, 5, 4) + timedelta(days=idx * 7), target_end_date=date(2026, 9, 18) + timedelta(days=idx * 14), status=ProjectStatus(status))
        db.add(project); projects.append(project)
    db.flush()
    for project_idx, project in enumerate(projects):
        chain = []
        for task_idx, name in enumerate(TASK_NAMES[project.name]):
            bucket = task_idx % 10
            status = TaskStatus.TODO if bucket < 3 else TaskStatus.IN_PROGRESS if bucket < 7 else TaskStatus.DONE if bucket < 9 else TaskStatus.BLOCKED
            if project.status == ProjectStatus.COMPLETED: status = TaskStatus.DONE
            progress = 100.0 if status == TaskStatus.DONE else 55.0 if status == TaskStatus.IN_PROGRESS else 0.0
            estimate = float(8 + ((task_idx + project_idx * 3) % 8) * 8)
            assignee = employees[(task_idx + project_idx * 2) % len(employees)]
            task = Task(tenant_id=org.organization_id, project_id=project.project_id, name=name, assigned_person_id=assignee.employee_id, estimated_hours=estimate, actual_hours_completed=round(estimate * progress / 100, 1), progress_percent=progress, start_date=project.start_date + timedelta(days=task_idx * 2), deadline=project.start_date + timedelta(days=task_idx * 2 + 14), priority=TaskPriority.P1 if bucket in (3, 9) else TaskPriority.P2, status=status)
            db.add(task); chain.append(task)
        db.flush()
        for task_idx in range(1, len(chain)):
            chain[task_idx].depends_on.append(chain[task_idx - 1])
    db.commit()
    return org
