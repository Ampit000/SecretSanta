import { gql } from '@apollo/client/core'

export const REGISTER_USER = gql`
  mutation RegisterUser($input: UserRegisterInput!) {
    registerUser(input: $input) {
      success
      message
      accessToken
      refreshToken
    }
  }
`

export const LOGIN_USER = gql`
  mutation LoginUser($input: UserLoginInput!) {
    loginUser(input: $input) {
      success
      message
      accessToken
      refreshToken
    }
  }
`

export const REFRESH_TOKEN = gql`
  mutation RefreshToken($refreshToken: String!) {
    refreshToken(refreshToken: $refreshToken) {
      success
      accessToken
      refreshToken
      message
    }
  }
`

export const GET_ROOMS = gql`
  query GetRooms {
    getRooms {
      id
      name
      status
      isMember
      isCreator
    }
  }
`

export const GET_ROOM_USERS = gql`
  query GetRoomUsers($roomId: Int!) {
    getRoomUsers(roomId: $roomId) {
      id
      name
      wishlist {
        id
        name
        url
      }
    }
  }
`

export const GET_MY_RECIPIENT = gql`
  query GetMyRecipient($roomId: Int!) {
    myRecipient(roomId: $roomId) {
      id
      name
      wishlist {
        id
        name
        url
      }
    }
  }
`

export const CREATE_ROOM = gql`
  mutation CreateRoom($input: CreateRoomInput!) {
    createRoom(input: $input) {
      id
      name
      status
      isMember
      isCreator
    }
  }
`

export const GET_MY_WISHLIST = gql`
  query GetMyWishlist {
    getMyWishlist {
      id
      name
      url
    }
  }
`

export const GET_ROOM_ASSIGNMENTS = gql`
  query GetRoomAssignments($roomId: Int!) {
    getRoomAssignments(roomId: $roomId) {
      giver { id name }
      recipient { id name }
    }
  }
`

export const JOIN_ROOM = gql`
  mutation JoinRoom($input: JoinRoomInput!) {
    joinRoom(input: $input) { success message roomId userId }
  }
`

export const START_ROOM = gql`
  mutation StartRoom($roomId: Int!) {
    startRoom(roomId: $roomId) { id name status isMember isCreator }
  }
`

export const COMPLETE_ROOM = gql`
  mutation CompleteRoom($roomId: Int!) {
    completeRoom(roomId: $roomId) { id name status isMember isCreator }
  }
`

export const GET_ROOM_ACTIVITY = gql`
  query GetRoomActivity($roomId: Int!) {
    getRoomActivity(roomId: $roomId) {
      id eventType message roomStatus actorName createdAt
    }
  }
`

export const ROOM_ACTIVITY_SUBSCRIPTION = gql`
  subscription RoomActivity($roomId: Int!) {
    roomActivity(roomId: $roomId) {
      id eventType message roomStatus actorName createdAt
    }
  }
`

export const ADD_GIFT = gql`
  mutation AddGift($input: AddGiftInput!) {
    addGift(input: $input) {
      id
      name
      url
    }
  }
`
