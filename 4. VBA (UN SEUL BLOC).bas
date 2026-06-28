Option Explicit

Public currentUserID As Long
Public userIP As String
Public userCountry As String
Public userCity As String

Sub SendEventToSOC(actionName As String)

    Dim http As Object
    Set http = CreateObject("MSXML2.XMLHTTP")

    Dim json As String

    json = "{""user_id"":" & currentUserID & _
           ",""action"":""" & actionName & """" & _
           ",""ip"":""" & userIP & """" & _
           ",""country"":""" & userCountry & """" & _
           ",""city"":""" & userCity & """}"

    http.Open "POST", "http://localhost:8000/event", False
    http.setRequestHeader "Content-Type", "application/json"
    http.Send json

End Sub

Sub TestSOC()

    currentUserID = 1
    userIP = "102.65.10.22"
    userCountry = "RDC"
    userCity = "Goma"

    Call SendEventToSOC("LOGIN SUCCESS")

End Sub