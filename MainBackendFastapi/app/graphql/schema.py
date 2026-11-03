import strawberry

from app.graphql.mutations import Mutation
from app.graphql.queries import Query, Subscription


schema = strawberry.Schema(query=Query, mutation=Mutation, subscription=Subscription)
