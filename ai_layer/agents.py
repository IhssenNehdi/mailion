from langsmith import traceable
from ai_layer import prompts
from langchain_core.prompts import ChatPromptTemplate
from ai_layer.ai_models_manager import Agent_LLM, llm 


emails_classificator_agent_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", prompts.classification_agent_prompt),
        (
   "human",
            [
                {"type": "text", "text": "This is the email to be analyzed : \n {email}"},
            ],
        ),
    ]
)

emails_classificator_agent_chain = emails_classificator_agent_prompt | llm

@traceable
async def emails_classificator_agent(email: str):

    print("=========== emails_classificator_agent satrted analyzing email ===========")

    output = await emails_classificator_agent_chain.ainvoke({
        "email": email,
    })
    content = getattr(output, "content", output)

    print("============================== emails_classificator_agent Output =====================================")
    print(content)
    print("============================== emails_classificator_agent Output =====================================")

    print("=========== emails_classificator_agent finished analyzing input ===========") 

    return content



#############################################################################################



@traceable
async def mailion_agent(emails: list | None = None, messages: list | None = None):
    print("=========== mailion_agent started analyzing email ===========")
    
    if messages is None:
        messages = []

    human_parts = [
        {
            "type": "text",
            "text": "Ongoing conversation with user:\n{messages}",
        }
    ]

    if emails is not None:
        human_parts.append(
            {
                "type": "text",
                "text": "Retrieved emails:\n{emails}",
            }
        )
    
    mailion_agent_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", prompts.mailion_agent_prompt),
        (
   "human",human_parts
        ),
    ]
)
    
    mailion_agent_chain = mailion_agent_prompt | Agent_LLM

    output = await mailion_agent_chain.ainvoke({
        "emails": emails,
        "messages": messages,
    })
    content = getattr(output, "content", output)

    print("============================== mailion_agent Output =====================================")
    print(content)
    print("============================== mailion_agent Output =====================================")

    print("=========== mailion_agent finished analyzing input ===========") 

    return content
